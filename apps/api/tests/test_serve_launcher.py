"""Tests for the cross-platform local stack launcher (scripts/serve.py).

The launcher lives at the repository root because it owns both apps. It is
tested here because this is the repository's pytest root; keeping the test
beside the backend suite means a change to port handling or service probes is
caught by the normal `pytest` run.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
LAUNCHER = REPO / "scripts" / "serve.py"

_spec = importlib.util.spec_from_file_location("citelatch_serve", LAUNCHER)
assert _spec is not None and _spec.loader is not None
serve = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(serve)


def test_load_ports_reads_canonical_registry() -> None:
    ports = serve.load_ports()
    assert ports["backend"] == 8000
    assert ports["frontend"] == 5173
    assert ports["mongodb"] == 27017
    assert ports["ollama"] == 11434


def test_load_ports_honours_a_modified_registry(tmp_path: Path, monkeypatch) -> None:
    custom = tmp_path / "ports.yaml"
    custom.write_text(
        "version: 1\nports:\n  backend: 9123\n  frontend: 9124\nhosts:\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(serve, "PORTS_YAML", custom)
    ports = serve.load_ports()
    assert ports["backend"] == 9123
    assert ports["frontend"] == 9124
    # Unspecified services keep their documented defaults.
    assert ports["mongodb"] == 27017


def test_load_ports_falls_back_when_registry_is_missing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(serve, "PORTS_YAML", tmp_path / "absent.yaml")
    assert serve.load_ports() == serve.DEFAULT_PORTS


def test_mongodb_probe_uses_tcp_not_http(monkeypatch) -> None:
    calls = []

    class _Socket:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    def fake_connect(address, timeout):
        calls.append((address, timeout))
        return _Socket()

    monkeypatch.setattr(serve.socket, "create_connection", fake_connect)
    assert serve.probe("mongodb", serve.DEFAULT_PORTS) is True
    assert calls == [(("127.0.0.1", 27017), 5.0)]


def test_backend_probe_uses_http_health(monkeypatch) -> None:
    seen = []

    class _Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    def fake_open(url, timeout):
        seen.append((url, timeout))
        return _Response()

    monkeypatch.setattr(serve.urllib.request, "urlopen", fake_open)
    assert serve.probe("backend", serve.DEFAULT_PORTS) is True
    assert seen[0][0] == "http://127.0.0.1:8000/api/v1/health"


def test_probe_returns_false_on_connection_error(monkeypatch) -> None:
    def fake_open(*_args, **_kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(serve.urllib.request, "urlopen", fake_open)
    assert serve.probe("frontend", serve.DEFAULT_PORTS) is False


def test_port_pids_parses_lsof_output(monkeypatch) -> None:
    class _Result:
        stdout = "4242\n4243\n"

    monkeypatch.setattr(serve.os, "name", "posix")
    monkeypatch.setattr(serve.shutil, "which", lambda _name: "/usr/sbin/lsof")
    monkeypatch.setattr(serve.subprocess, "run", lambda *_a, **_kw: _Result())
    assert serve.port_pids(8000) == {4242, 4243}


def test_clear_stale_listeners_keeps_tracked_pid(monkeypatch) -> None:
    stopped = []
    monkeypatch.setattr(serve, "port_pids", lambda _port: {100, 200})
    monkeypatch.setattr(serve, "terminate", lambda pid: stopped.append(pid))
    monkeypatch.setattr(serve, "_pid_cmdline", lambda _pid: "uvicorn app.main:app")
    monkeypatch.setattr(serve.os, "getpid", lambda: 999)
    state = {"backend": {"pid": 100}}

    serve.clear_stale_listeners("backend", serve.DEFAULT_PORTS, state)

    assert stopped == [200]


def test_clear_stale_listeners_leaves_unattributed_pid_alone(monkeypatch) -> None:
    """A foreign process holding the port must never be killed (PID reuse)."""
    stopped = []
    monkeypatch.setattr(serve, "port_pids", lambda _port: {200})
    monkeypatch.setattr(serve, "terminate", lambda pid: stopped.append(pid))
    monkeypatch.setattr(serve, "_pid_cmdline", lambda _pid: "python other_project.py")
    monkeypatch.setattr(serve.os, "getpid", lambda: 999)

    serve.clear_stale_listeners("backend", serve.DEFAULT_PORTS, {})

    assert stopped == []


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("VITE_API_URL=\n", False),
        ("VITE_API_URL=http://localhost:8000\n", True),
        ("# comment\nVITE_API_BASE_URL = https://api.example.com\n", True),
        ("VITE_BACKEND_PORT=8000\n", False),
    ],
)
def test_remote_api_override_detects_proxy_bypass(
    tmp_path: Path, monkeypatch, content: str, expected: bool
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(content, encoding="utf-8")
    monkeypatch.setattr(serve, "WEB_DIR", tmp_path)
    assert serve.remote_api_override() is expected


def test_state_dir_is_scoped_per_repository(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    first = serve.state_dir()
    second = serve.state_dir()
    assert first == second
    assert first.parent == tmp_path
    assert (first / "state.json").name == "state.json"


def test_state_round_trip(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    assert serve.read_state() == {}
    serve.write_state({"backend": {"pid": 1234}})
    assert serve.read_state() == {"backend": {"pid": 1234}}
    assert json.loads(serve.state_file().read_text(encoding="utf-8"))["backend"]["pid"] == 1234


def test_status_reports_down_services(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(serve, "probe", lambda *_args, **_kwargs: False)
    assert serve.cmd_status(serve.DEFAULT_PORTS) == 0
    out = capsys.readouterr().out
    assert "backend" in out and "DOWN" in out
    assert "frontend" in out


def test_cli_help_is_cross_platform() -> None:
    result = subprocess.run(
        [sys.executable, str(LAUNCHER), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "doctor" in result.stdout
    assert "serve" in result.stdout


@pytest.mark.parametrize("command", ["doctor", "status", "stop"])
def test_subcommands_exist(command: str) -> None:
    result = subprocess.run(
        [sys.executable, str(LAUNCHER), command, "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0


def test_docker_files_decouple_dbs_for_lower_load() -> None:
    """App Compose uses host/embedded DBs by default and gates qdrant behind profiles."""
    import yaml

    root = Path(__file__).resolve().parents[3]
    app_compose = yaml.safe_load((root / "docker-compose.yml").read_text(encoding="utf-8"))
    dockerfile = (root / "apps" / "api" / "Dockerfile").read_text(encoding="utf-8")

    assert "profiles" in app_compose["services"]["qdrant"]
    assert "depends_on" not in app_compose["services"]["api"]
    assert "mongodb" not in app_compose["services"]
    for port_spec in app_compose["services"]["api"]["ports"]:
        assert str(port_spec).startswith("127.0.0.1:")
    assert "--no-proxy-headers" in dockerfile
    assert "--workers 1" in dockerfile
    assert "QDRANT_DATA_DIR=/app/data/qdrant" in dockerfile
    assert "USER citelatch" in dockerfile


def test_doctor_accepts_external_mongo_without_ollama(tmp_path, monkeypatch):
    monkeypatch.setattr(serve, "REPO", tmp_path)
    monkeypatch.setattr(serve, "API_DIR", tmp_path)
    monkeypatch.setattr(serve, "WEB_DIR", tmp_path)
    (tmp_path / ".env").touch()
    (tmp_path / "node_modules").mkdir()
    cache = tmp_path / ".model_cache"
    cache.mkdir()
    for name in ("embedding.onnx", "reranker-model_int8.onnx"):
        (cache / name).touch()
    monkeypatch.setattr(serve, "find_python", lambda: sys.executable)
    monkeypatch.setattr(serve, "find_npm", lambda: "npm")
    monkeypatch.setattr(serve.shutil, "which", lambda name: None)
    monkeypatch.setattr(serve, "probe", lambda service, ports: service == "mongodb")
    assert serve.cmd_doctor(serve.DEFAULT_PORTS) == 0
    monkeypatch.setattr(serve, "probe", lambda *_: False)
    assert serve.cmd_doctor(serve.DEFAULT_PORTS) == 1


def test_default_ports_include_all_local_llms() -> None:
    ports = serve.load_ports()
    assert ports["ollama"] == 11434
    assert ports["llamacpp"] == 9931
    assert ports["mlx"] == 8080


def test_llm_status_warns_when_multiple_servers_up(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(serve, "probe", lambda svc, _ports: svc in ("ollama", "mlx"))
    assert serve.cmd_llm_status(serve.DEFAULT_PORTS) == 0
    out = capsys.readouterr().out
    assert "ollama" in out and "mlx" in out and "llamacpp / llama-app" in out
    assert "WARNING: multiple local model servers running" in out


def test_llm_start_refuses_second_server_without_replace(
    capsys, monkeypatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(serve, "probe", lambda svc, _ports: svc == "mlx")
    ns = serve.argparse.Namespace(
        provider="ollama",
        model=None,
        port=None,
        detach=True,
        replace=False,
        allow_multiple=False,
    )
    assert serve.cmd_llm_start(ns, serve.DEFAULT_PORTS) == 1
    err = capsys.readouterr().err
    assert "REFUSING to start 'ollama'" in err
    assert "mlx" in err


def test_llm_start_replace_stops_other_managed_server(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    serve.write_state({"mlx": {"pid": 555}, "backend": {"pid": 111}})
    stopped: list[int] = []
    started: list[tuple[str, list[str]]] = []

    up = {"mlx": True, "ollama": False}
    monkeypatch.setattr(serve, "probe", lambda svc, _ports: up.get(svc, False))
    monkeypatch.setattr(serve, "alive", lambda pid: pid in (555, 111))

    def fake_terminate(pid: int) -> None:
        stopped.append(pid)
        if pid == 555:
            up["mlx"] = False

    def fake_start(name: str, cmd: list[str], _cwd: Path, state: dict) -> bool:
        started.append((name, cmd))
        state[name] = {"pid": 777}
        serve.write_state(state)
        return True

    monkeypatch.setattr(serve, "terminate", fake_terminate)
    monkeypatch.setattr(serve, "start_service", fake_start)
    monkeypatch.setattr(serve, "wait_for", lambda *_a, **_kw: True)
    monkeypatch.setattr(
        serve.shutil, "which", lambda name: "/usr/bin/ollama" if name == "ollama" else None
    )

    ns = serve.argparse.Namespace(
        provider="ollama",
        model=None,
        port=None,
        detach=True,
        replace=True,
        allow_multiple=False,
    )
    assert serve.cmd_llm_start(ns, serve.DEFAULT_PORTS) == 0
    assert stopped == [555]
    assert started == [("ollama", ["/usr/bin/ollama", "serve"])]
    final_state = serve.read_state()
    assert "mlx" not in final_state
    assert final_state["backend"]["pid"] == 111
    assert final_state["ollama"]["pid"] == 777


def test_llm_stop_preserves_app_services(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    serve.write_state({"mlx": {"pid": 555}, "backend": {"pid": 111}, "frontend": {"pid": 222}})
    stopped: list[int] = []
    monkeypatch.setattr(serve, "alive", lambda pid: pid in (555, 111, 222))
    monkeypatch.setattr(serve, "terminate", lambda pid: stopped.append(pid))

    assert serve.cmd_llm_stop("mlx") == 0
    assert stopped == [555]
    remaining = serve.read_state()
    assert "mlx" not in remaining
    assert remaining["backend"]["pid"] == 111
    assert remaining["frontend"]["pid"] == 222


def test_llm_start_llama_app_detects_running_port(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CITELATCH_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(serve, "probe", lambda svc, _ports: svc == "llamacpp")
    ns = serve.argparse.Namespace(
        provider="llama-app",
        model=None,
        port=None,
        detach=False,
        replace=False,
        allow_multiple=False,
    )
    assert serve.cmd_llm_start(ns, serve.DEFAULT_PORTS) == 0
    assert "llamacpp is already UP" in capsys.readouterr().out


def test_build_llm_command_llamacpp_with_model_path(monkeypatch) -> None:
    monkeypatch.setattr(
        serve.shutil,
        "which",
        lambda name: "/usr/bin/llama-server" if name == "llama-server" else None,
    )
    built = serve._build_llm_command(
        "llamacpp", serve.DEFAULT_PORTS, model="/tmp/demo.gguf", port=9940
    )
    assert built is not None
    cmd, _cwd, label = built
    assert label == "llamacpp"
    assert cmd[:4] == ["/usr/bin/llama-server", "--model", "/tmp/demo.gguf", "--alias"]
    assert "--port" in cmd and "9940" in cmd
    assert "--parallel" in cmd and "1" in cmd
