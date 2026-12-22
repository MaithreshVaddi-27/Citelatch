#!/usr/bin/env python3
"""Cross-platform local stack launcher for CiteLatch.

One entry point for macOS, Linux and Windows. Uses only the Python standard
library, reads every port from config/ports.yaml (the repository's single
source of truth), and never hardcodes an OS-specific binary path.

    python scripts/serve.py doctor
    python scripts/serve.py serve --detach
    python scripts/serve.py llm status
    python scripts/serve.py llm start mlx --detach
    python scripts/serve.py llm start ollama --replace --detach
    python scripts/serve.py llm stop ollama
    python scripts/serve.py status
    python scripts/serve.py stop

Windows: powershell -ExecutionPolicy Bypass -File scripts\\serve.ps1 serve
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
API_DIR = REPO / "apps" / "api"
WEB_DIR = REPO / "apps" / "web"
PORTS_YAML = REPO / "config" / "ports.yaml"

DEFAULT_PORTS = {
    "backend": 8000,
    "frontend": 5173,
    "ollama": 11434,
    "llamacpp": 9931,
    "mlx": 8080,
    "mongodb": 27017,
}

LLM_SERVICES = ("ollama", "llamacpp", "mlx")

# Health probes. The backend's /api/v1/health is a real readiness signal;
# for the other services a successful TCP connect or model-list check is enough.
PROBES = {
    "mongodb": ("/", None),
    "ollama": ("/api/tags", "ollama"),
    "llamacpp": ("/v1/models", "llamacpp"),
    "mlx": ("/v1/models", "mlx"),
    "backend": ("/api/v1/health", "backend"),
    "frontend": ("/", "frontend"),
}


def load_ports() -> dict[str, int]:
    """Read the canonical port registry without needing PyYAML installed."""
    ports = dict(DEFAULT_PORTS)
    try:
        lines = PORTS_YAML.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ports

    in_ports = False
    for line in lines:
        if line.startswith("ports:"):
            in_ports = True
            continue
        if in_ports and line.strip() and not line[0].isspace():
            break
        if not in_ports:
            continue
        match = re.match(r"^  ([a-z_]+):\s*(\d+)\s*(?:#.*)?$", line)
        if match:
            ports[match.group(1)] = int(match.group(2))
    return ports


def state_dir() -> Path:
    """Per-repository scratch dir under the OS temp folder."""
    override = os.environ.get("CITELATCH_STATE_DIR") or os.environ.get("TRUSTRAG_STATE_DIR")
    base = Path(override) if override else Path(tempfile.gettempdir()) / "citelatch-serve"
    # Used only to namespace scratch files, never for security.
    key = hashlib.sha1(str(REPO).encode("utf-8"), usedforsecurity=False).hexdigest()[:8]
    path = base / key
    path.mkdir(parents=True, exist_ok=True)
    return path


def state_file() -> Path:
    return state_dir() / "state.json"


def read_state() -> dict:
    try:
        data = json.loads(state_file().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_state(state: dict) -> None:
    state_file().write_text(json.dumps(state, indent=2), encoding="utf-8")


def base_url(service: str, ports: dict[str, int]) -> str:
    key = ports.get(service, DEFAULT_PORTS.get(service, 0))
    return f"http://127.0.0.1:{key}"


def probe(service: str, ports: dict[str, int], timeout: float = 5.0) -> bool:
    path, port_key = PROBES[service]
    port = ports.get(port_key, DEFAULT_PORTS.get(port_key, 0)) if port_key else ports[service]
    if path == "/" and service == "mongodb":
        # MongoDB speaks its own wire protocol, not HTTP. A TCP connect is the
        # correct readiness signal; an HTTP probe could never succeed here.
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=timeout):
                return True
        except OSError:
            return False
    url = f"http://127.0.0.1:{port}{path}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return 200 <= response.status < 400
    except (urllib.error.URLError, OSError, ValueError):
        return False


def wait_for(service: str, ports: dict[str, int], tries: int = 60, delay: float = 1.0) -> bool:
    for _ in range(tries):
        if probe(service, ports):
            return True
        time.sleep(delay)
    return False


def windows_tool(name: str) -> str:
    """Absolute path to a Windows system tool (avoid PATH hijacking)."""
    found = shutil.which(name)
    if found:
        return found
    windir = os.environ.get("WINDIR", r"C:\Windows")
    return str(Path(windir) / "System32" / f"{name}.exe")


def alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        result = subprocess.run(  # noqa: S603 — resolved binary path, fixed argv
            [windows_tool("tasklist"), "/FI", f"PID eq {pid}"],
            capture_output=True,
            text=True,
            check=False,
        )
        return str(pid) in result.stdout
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def terminate(pid: int) -> None:
    if not alive(pid):
        return
    if os.name == "nt":
        subprocess.run(  # noqa: S603 — resolved binary path, fixed argv
            [windows_tool("taskkill"), "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            check=False,
        )
    else:
        try:
            # Daemons start in their own session, so the recorded PID is the
            # process-group leader. Killing the group also reaps stray children.
            os.killpg(os.getpgid(pid), signal.SIGTERM)
        except (OSError, PermissionError):
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass


def port_pids(port: int) -> set[int]:
    """PIDs currently listening on a TCP port, using only OS tools.

    A stale server that still owns the port is worse than no server: the
    launcher starts a second process, which then cannot open embedded Qdrant
    storage and fails on every retrieval. Resolve owners before starting.
    """
    pids: set[int] = set()
    if os.name == "nt":
        netstat = windows_tool("netstat")
        result = subprocess.run(  # noqa: S603 — resolved system tool, fixed argv
            [netstat, "-ano", "-p", "TCP"], capture_output=True, text=True, check=False
        )
        for line in result.stdout.splitlines():
            parts = line.split()
            if (
                len(parts) >= 5
                and parts[-2].upper() == "LISTENING"
                and parts[1].endswith(f":{port}")
            ):
                if parts[-1].isdigit():
                    pids.add(int(parts[-1]))
        return pids

    lsof = shutil.which("lsof")
    if not lsof:
        return pids
    result = subprocess.run(  # noqa: S603 — resolved system tool, fixed argv
        [lsof, "-ti", f"tcp:{port}"], capture_output=True, text=True, check=False
    )
    for line in result.stdout.splitlines():
        if line.strip().isdigit():
            pids.add(int(line.strip()))
    return pids


def _pid_cmdline(pid: int) -> str:
    """Best-effort command line for a PID; '' when it cannot be determined.

    Used as an identity check before killing: a port holder we cannot
    attribute to CiteLatch must never be terminated (PID reuse / foreign apps).
    """
    try:
        if os.name == "nt":
            ps = shutil.which("powershell") or shutil.which("powershell.exe")
            if not ps:
                return ""
            res = subprocess.run(  # noqa: S603 — resolved binary, numeric pid only
                [
                    ps,
                    "-NoProfile",
                    "-Command",
                    f"(Get-CimInstance Win32_Process -Filter 'ProcessId={pid}').CommandLine",
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
            return (res.stdout or "").strip()
        proc_cmdline = Path(f"/proc/{pid}/cmdline")
        if proc_cmdline.is_file():
            return proc_cmdline.read_bytes().replace(b"\0", b" ").decode(errors="replace")
        ps_bin = shutil.which("ps")
        if not ps_bin:
            return ""
        res = subprocess.run(  # noqa: S603 — resolved binary, numeric pid only
            [ps_bin, "-p", str(pid), "-o", "args="],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        return (res.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def clear_stale_listeners(service: str, ports: dict[str, int], state: dict) -> None:
    """Terminate untracked CiteLatch processes holding a port before starting.

    Only kills listeners whose command line identifies them as this stack's
    backend (uvicorn app.main) or frontend (vite). Anything else — including
    processes whose identity cannot be determined — is left alone and warned.
    """
    port_key = "backend" if service == "backend" else "frontend"
    port = ports.get(port_key, DEFAULT_PORTS[port_key])
    markers = ("uvicorn", "app.main") if port_key == "backend" else ("vite",)
    tracked = {int(entry.get("pid", 0)) for entry in state.values()}
    for pid in port_pids(port):
        if pid in tracked or pid == os.getpid():
            continue
        cmdline = _pid_cmdline(pid)
        if any(marker in cmdline for marker in markers):
            terminate(pid)
            print(f"[serve] cleared stale listener on :{port} (pid {pid})")
        else:
            print(
                f"[serve] WARNING: :{port} held by unattributed pid {pid} "
                f"({cmdline[:120] or 'identity unknown'}) — leaving it alone"
            )


def find_python() -> str | None:
    """Backend interpreter: explicit override, project venv, then PATH."""
    candidates = []
    override = os.environ.get("CITELATCH_PYTHON") or os.environ.get("TRUSTRAG_PYTHON")
    if override:
        candidates.append(override)
    candidates += [
        str(API_DIR / ".venv" / "Scripts" / "python.exe"),
        str(API_DIR / ".venv" / "bin" / "python"),
        sys.executable,
    ]
    for candidate in candidates:
        if not candidate:
            continue
        exe = shutil.which(candidate) or candidate
        if Path(exe).is_absolute() and not Path(exe).exists():
            continue
        try:
            check = subprocess.run(  # noqa: S603 — validated interpreter path, fixed argv
                [
                    exe,
                    "-c",
                    "import sys, uvicorn; sys.exit(not ((3, 11) <= sys.version_info < (3, 13)))",
                ],
                capture_output=True,
                timeout=20,
                check=False,
            )
            if check.returncode == 0:
                return exe
        except (OSError, subprocess.SubprocessError):
            continue
    return None


def find_npm() -> str | None:
    return shutil.which("npm") or shutil.which("npm.cmd")


def start_daemon(name: str, command: list[str], cwd: Path) -> int:
    log = state_dir() / f"{name}.log"
    with log.open("ab", buffering=0) as handle:
        options = {
            "stdout": handle,
            "stderr": subprocess.STDOUT,
            "stdin": subprocess.DEVNULL,
            "cwd": str(cwd),
        }
        if os.name == "nt":
            flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            flags |= getattr(subprocess, "DETACHED_PROCESS", 0)
            options["creationflags"] = flags
        else:
            options["start_new_session"] = True
        process = subprocess.Popen(command, **options)  # noqa: S603 — argv built by this module
    return process.pid


def start_service(name: str, command: list[str], cwd: Path, state: dict) -> bool:
    pid = start_daemon(name, command, cwd)
    state[name] = {"pid": pid, "log": str(state_dir() / f"{name}.log")}
    write_state(state)
    print(f"[serve] started {name} (pid {pid})")
    return True


def remote_api_override() -> bool:
    """True when apps/web/.env points the frontend at a remote API origin.

    The Vite dev proxy is the supported local path: it keeps /api on the same
    origin, so no CORS header has to be configured. A non-empty VITE_API_URL
    silently bypasses it and produces an "API offline" dashboard.
    """
    env_file = WEB_DIR / ".env"
    try:
        lines = env_file.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        if key.strip() in ("VITE_API_URL", "VITE_API_BASE_URL") and value.strip():
            return True
    return False


def cmd_doctor(ports: dict[str, int]) -> int:
    running = {service: probe(service, ports) for service in PROBES}
    checks: list[tuple[str, bool, str]] = [
        ("ports registry", PORTS_YAML.exists(), str(PORTS_YAML)),
        ("root .env", (REPO / ".env").exists(), "copy .env.example to .env"),
        ("backend venv python", find_python() is not None, "pip install -e '.[dev]' in apps/api"),
        ("npm", find_npm() is not None, "install Node.js 22+"),
        ("frontend deps", (WEB_DIR / "node_modules").exists(), "npm ci in apps/web"),
        # A local VITE_API_URL bypasses the Vite dev proxy and breaks CORS.
        # .env.example documents the empty value for exactly this reason.
        (
            "dev proxy unblocked",
            not remote_api_override(),
            "clear VITE_API_URL in apps/web/.env for local development",
        ),
        (
            "onnx models",
            len(list((API_DIR / ".model_cache").glob("*.onnx"))) >= 2,
            "python scripts/setup/bootstrap.py",
        ),
        (
            "mongod",
            running["mongodb"] or shutil.which("mongod") is not None,
            "install mongod or start MongoDB on the configured port",
        ),
    ]
    failed = 0
    for name, ok, hint in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name:22} {'' if ok else hint}")
        failed += 0 if ok else 1
    for service, up in running.items():
        state = "PASS" if up else "DOWN"
        print(f"{state}  {service} ({base_url(service, ports)})")
    return 1 if failed else 0


def cmd_status(ports: dict[str, int]) -> int:
    state = read_state()
    for service in ("mongodb", "ollama", "llamacpp", "mlx", "backend", "frontend"):
        entry = state.get(service, {})
        pid = entry.get("pid", 0)
        url = base_url(service, ports)
        status = "UP" if probe(service, ports) else "DOWN"
        owner = f" pid={pid}" if alive(pid) else ""
        print(f"{service:10} {status:4} {url}{owner}")
    up_llms = [svc for svc in LLM_SERVICES if probe(svc, ports)]
    if len(up_llms) > 1:
        print(
            f"[serve] WARNING: multiple local model servers running ({', '.join(up_llms)}). "
            "Stop unused ones to reduce RAM/memory pressure."
        )
    return 0


def _stop_managed(services: tuple[str, ...], state: dict) -> list[str]:
    """Stop only the named services if tracked by this launcher."""
    stopped: list[str] = []
    for service in services:
        entry = state.get(service)
        if not entry:
            continue
        pid = int(entry.get("pid", 0))
        if alive(pid):
            terminate(pid)
            print(f"[serve] stopped {service} (pid {pid})")
            stopped.append(service)
        state.pop(service, None)
    write_state(state)
    return stopped


def _build_llm_command(
    provider: str,
    ports: dict[str, int],
    *,
    model: str | None = None,
    port: int | None = None,
) -> tuple[list[str], Path, str] | None:
    """Return (command, cwd, error_message_if_none) for a local LLM server."""
    target_port = port or ports.get(provider, DEFAULT_PORTS[provider])
    if provider == "ollama":
        exe = shutil.which("ollama")
        if not exe:
            print("[serve] ERROR: 'ollama' not found on PATH.", file=sys.stderr)
            return None
        return ([exe, "serve"], REPO, "ollama")

    if provider == "mlx":
        script = REPO / "scripts" / "servers" / "start_mlx_server.sh"
        bash = shutil.which("bash")
        if os.name != "nt" and bash and script.exists():
            cmd = [bash, str(script)]
            if model:
                cmd.append(model)
            if port is not None:
                cmd += ["--port", str(target_port)]
            return (cmd, REPO, "mlx")
        mlx_exe = shutil.which("mlx_lm.server")
        if not mlx_exe:
            print(
                "[serve] ERROR: 'mlx_lm.server' not found. Install mlx-lm on Apple Silicon.",
                file=sys.stderr,
            )
            return None
        cmd = [mlx_exe, "--prompt-cache-size", "1", "--port", str(target_port)]
        if model:
            cmd += ["--model", model]
        return (cmd, REPO, "mlx")

    if provider == "llamacpp":
        llama_exe = shutil.which("llama-server")
        if model:
            if not llama_exe:
                print(
                    "[serve] ERROR: 'llama-server' not found on PATH.",
                    file=sys.stderr,
                )
                return None
            return (
                [
                    llama_exe,
                    "--model",
                    model,
                    "--alias",
                    "local-model",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(target_port),
                    "--ctx-size",
                    "4096",
                    "--parallel",
                    "1",
                ],
                REPO,
                "llamacpp",
            )
        script = REPO / "scripts" / "servers" / "start_local_llm.sh"
        bash = shutil.which("bash")
        if os.name != "nt" and bash and script.exists():
            cmd = [bash, str(script)]
            if port is not None:
                cmd += ["--port", str(target_port)]
            return (cmd, REPO, "llamacpp")
        print(
            "[serve] ERROR: specify --model <path-to.gguf> with llama-server on this platform.",
            file=sys.stderr,
        )
        return None

    print(f"[serve] ERROR: unknown LLM provider '{provider}'.", file=sys.stderr)
    return None


def cmd_llm_status(ports: dict[str, int]) -> int:
    state = read_state()
    up_llms = []
    for service in LLM_SERVICES:
        entry = state.get(service, {})
        pid = int(entry.get("pid", 0))
        up = probe(service, ports)
        if up:
            up_llms.append(service)
        owner = f" pid={pid}" if alive(pid) else ""
        label = "llamacpp / llama-app" if service == "llamacpp" else service
        print(f"{label:20} {'UP' if up else 'DOWN':4} {base_url(service, ports)}{owner}")
    if len(up_llms) > 1:
        print(
            f"[serve] WARNING: multiple local model servers running ({', '.join(up_llms)}). "
            "Stop unused ones to reduce RAM/memory pressure."
        )
    elif not up_llms:
        print(
            "[serve] no local model server running "
            "(start one with: scripts/serve.py llm start <ollama|mlx|llamacpp|llama-app>)"
        )
    return 0


def cmd_llm_stop(target: str) -> int:
    state = read_state()
    targets = LLM_SERVICES if target == "all" else (target,)
    stopped = _stop_managed(targets, state)
    if not stopped:
        print(f"[serve] no launcher-managed LLM server to stop for '{target}'")
    return 0


def cmd_llm_start(args: argparse.Namespace, ports: dict[str, int]) -> int:
    provider = args.provider
    service_key = "llamacpp" if provider == "llama-app" else provider
    state = read_state()

    others_up = [svc for svc in LLM_SERVICES if svc != service_key and probe(svc, ports)]
    if others_up:
        if args.replace:
            _stop_managed(tuple(others_up), state)
            still_up = [svc for svc in others_up if probe(svc, ports)]
            if still_up:
                print(
                    f"[serve] WARNING: unmanaged model server(s) still running: "
                    f"{', '.join(still_up)}. Close them manually to free RAM.",
                    file=sys.stderr,
                )
        elif not args.allow_multiple:
            print(
                f"[serve] REFUSING to start '{provider}': other local model server(s) already "
                f"running ({', '.join(others_up)}). Pass --replace to stop managed ones first, "
                "or --allow-multiple to run concurrently (higher RAM usage).",
                file=sys.stderr,
            )
            return 1

    if probe(service_key, ports):
        print(f"[serve] {service_key} is already UP at {base_url(service_key, ports)}")
        return 0

    if provider == "llama-app":
        if sys.platform == "darwin" and shutil.which("open"):
            subprocess.run(["open", "-a", "Llama"], check=False)  # noqa: S607
            print(
                f"[serve] requested Llama App launch (expected at {base_url('llamacpp', ports)}). "
                "Manage or quit it from the menu bar icon."
            )
            return 0
        print(
            "[serve] Open Llama App manually from your Start menu / applications list "
            f"(expected at {base_url('llamacpp', ports)})."
        )
        return 0

    built = _build_llm_command(provider, ports, model=args.model, port=args.port)
    if built is None:
        return 1
    cmd, cwd, _label = built

    if args.detach:
        start_service(service_key, cmd, cwd, state)
        check_ports = dict(ports)
        if args.port is not None:
            check_ports[service_key] = args.port
        if wait_for(service_key, check_ports, tries=60, delay=1.0):
            print(f"[serve] {service_key} ready at {base_url(service_key, check_ports)}")
        else:
            print(
                f"[serve] {service_key} started in background; still loading at "
                f"{base_url(service_key, check_ports)} (log: {state_dir() / f'{service_key}.log'})"
            )
        print(f"[serve] stop with: python scripts/serve.py llm stop {service_key}")
        return 0

    print(f"[serve] starting {service_key} in foreground (Ctrl+C to stop)")
    try:
        return subprocess.call(cmd, cwd=str(cwd))  # noqa: S603 — argv built by this module
    except KeyboardInterrupt:
        print(f"\n[serve] stopped {service_key}")
        return 0


def cmd_stop(ports: dict[str, int]) -> int:
    state = read_state()
    if not state:
        print("[serve] no recorded services to stop")
        return 0
    for service, entry in state.items():
        pid = int(entry.get("pid", 0))
        if alive(pid):
            terminate(pid)
            print(f"[serve] stopped {service} (pid {pid})")
    write_state({})
    return 0


def cmd_serve(args: argparse.Namespace, ports: dict[str, int]) -> int:
    state = read_state()
    only = args.only
    py = find_python()
    npm = find_npm()

    if only in ("all", "backend") and py is None:
        print(
            "[serve] no Python 3.11/3.12 with uvicorn found; run 'python scripts/serve.py doctor'",
            file=sys.stderr,
        )
        return 1
    if only in ("all", "frontend") and npm is None:
        print("[serve] npm not found; run 'python scripts/serve.py doctor'", file=sys.stderr)
        return 1
    if only in ("all", "frontend") and not (WEB_DIR / "node_modules").exists():
        print(
            f"[serve] frontend dependencies missing; run 'npm ci' in {WEB_DIR}",
            file=sys.stderr,
        )
        return 1

    if only in ("all", "backend") and not args.skip_deps:
        if not probe("mongodb", ports) and shutil.which("mongod"):
            dbpath = state_dir() / "mongodata"
            dbpath.mkdir(parents=True, exist_ok=True)
            start_service(
                "mongodb",
                [
                    "mongod",
                    "--dbpath",
                    str(dbpath),
                    "--port",
                    str(ports["mongodb"]),
                    "--logpath",
                    str(state_dir() / "mongod.log"),
                ],
                REPO,
                state,
            )
        if not probe("ollama", ports) and shutil.which("ollama") and not args.skip_ollama:
            start_service("ollama", ["ollama", "serve"], REPO, state)

    if only in ("all", "backend") and not probe("backend", ports):
        clear_stale_listeners("backend", ports, state)
        uvicorn_cmd = [
            py,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(ports["backend"]),
            "--log-level",
            "info",
        ]
        if not os.environ.get("FORWARDED_ALLOW_IPS"):
            uvicorn_cmd.append("--no-proxy-headers")
        start_service(
            "backend",
            uvicorn_cmd,
            API_DIR,
            state,
        )

    if only in ("all", "frontend") and not probe("frontend", ports):
        clear_stale_listeners("frontend", ports, state)
        env = dict(os.environ, VITE_BACKEND_PORT=str(ports["backend"]))
        with EnvOverride(env):
            pid = start_daemon(
                "frontend",
                [npm, "run", "dev", "--", "--host", "127.0.0.1", "--port", str(ports["frontend"])],
                WEB_DIR,
            )
        state["frontend"] = {"pid": pid, "log": str(state_dir() / "frontend.log")}
        write_state(state)
        print(f"[serve] started frontend (pid {pid})")

    deadlines = []
    for service in ("mongodb", "backend", "frontend"):
        if only == "frontend" and service != "frontend":
            continue
        if only == "backend" and service == "frontend":
            continue
        if service == "mongodb" and args.skip_deps:
            continue
        if not probe(service, ports) and not wait_for(service, ports):
            deadlines.append(service)
    if deadlines:
        print(f"[serve] did not become healthy: {', '.join(deadlines)}", file=sys.stderr)
        for service in deadlines:
            log = state_dir() / f"{service}.log"
            if log.exists():
                print(
                    f"--- {log} ---\n{log.read_text(encoding='utf-8', errors='replace')[-3000:]}",
                    file=sys.stderr,
                )
        return 1

    print(f"[serve] frontend  {base_url('frontend', ports)}")
    print(f"[serve] backend   {base_url('backend', ports)}")
    print(f"[serve] API docs  {base_url('backend', ports)}/docs")
    if args.detach:
        print("[serve] running in background. Stop with: python scripts/serve.py stop")
        return 0

    print("[serve] press Ctrl+C to stop all services")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[serve] stopping services")
        return cmd_stop(ports)


class EnvOverride:
    """Temporarily set environment variables for a subprocess launch."""

    def __init__(self, values: dict[str, str]) -> None:
        self.values = values
        self.previous: dict[str, str | None] = {}

    def __enter__(self) -> None:
        for key, value in self.values.items():
            self.previous[key] = os.environ.get(key)
            os.environ[key] = value

    def __exit__(self, *_args: object) -> None:
        for key, value in self.previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="check prerequisites and service health")
    sub.add_parser("status", help="show service health and recorded PIDs")
    sub.add_parser("stop", help="stop services started by this launcher")

    serve = sub.add_parser("serve", help="start the local stack")
    serve.add_argument("--only", choices=("all", "backend", "frontend"), default="all")
    serve.add_argument("--detach", action="store_true", help="start and exit (logs in temp dir)")
    serve.add_argument("--skip-deps", action="store_true", help="do not start Mongo/Ollama")
    serve.add_argument("--skip-ollama", action="store_true", help="do not start Ollama")

    llm = sub.add_parser(
        "llm",
        help="start, stop, or inspect one local model server separately to save RAM",
    )
    llm_sub = llm.add_subparsers(dest="llm_command", required=True)
    llm_sub.add_parser("status", help="show health and PIDs for local LLM servers")
    llm_start = llm_sub.add_parser("start", help="start a single local model server")
    llm_start.add_argument("provider", choices=("ollama", "mlx", "llamacpp", "llama-app"))
    llm_start.add_argument("--model", default=None, help="model ID (mlx) or GGUF path (llamacpp)")
    llm_start.add_argument("--port", type=int, default=None, help="override port from ports.yaml")
    llm_start.add_argument("--detach", action="store_true", help="start in background")
    llm_start.add_argument(
        "--replace",
        action="store_true",
        help="stop other launcher-managed LLM servers before starting",
    )
    llm_start.add_argument(
        "--allow-multiple",
        action="store_true",
        help="allow starting alongside another running LLM server (higher RAM usage)",
    )
    llm_stop = llm_sub.add_parser("stop", help="stop a launcher-managed local LLM server")
    llm_stop.add_argument(
        "provider", choices=("ollama", "mlx", "llamacpp", "all"), default="all", nargs="?"
    )

    args = parser.parse_args(argv)
    ports = load_ports()
    if args.command == "doctor":
        return cmd_doctor(ports)
    if args.command == "status":
        return cmd_status(ports)
    if args.command == "stop":
        return cmd_stop(ports)
    if args.command == "llm":
        if args.llm_command == "status":
            return cmd_llm_status(ports)
        if args.llm_command == "stop":
            return cmd_llm_stop(args.provider)
        return cmd_llm_start(args, ports)
    return cmd_serve(args, ports)


if __name__ == "__main__":
    raise SystemExit(main())
