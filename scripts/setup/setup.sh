#!/usr/bin/env bash
# CiteLatch — new-machine setup verifier (local-first, zero API keys required).
#
# Checks every local prerequisite and prints copy-paste fixes for whatever is
# missing. Idempotent and non-destructive: it never installs, overwrites, or
# starts anything — run it as often as you like.
#
# Usage:
#   ./scripts/setup/setup.sh
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PASS=0
FAIL=0

ok()   { PASS=$((PASS + 1)); echo "  ✓ $1"; }
warn() { FAIL=$((FAIL + 1)); echo "  ✗ $1"; echo "    → $2"; }

echo "[setup] CiteLatch local prerequisites — $ROOT_DIR"
echo
if [ "${OS:-}" = "Windows_NT" ]; then
  echo "  NOTE: native Windows shell detected — run this script under Git Bash or WSL:"
  echo "         Git Bash:  bash scripts/setup/setup.sh    WSL:  wsl ./scripts/setup/setup.sh"
fi
echo

echo "─ Toolchain ─"
if command -v uv >/dev/null 2>&1; then ok "uv $(uv --version 2>&1 | awk '{print $2}')"; else warn "uv not found" "Install uv (https://docs.astral.sh/uv/getting-started/installation/)"; fi
if command -v python3 >/dev/null 2>&1; then
  PYV="$(python3 --version 2>&1 | cut -d' ' -f2)"
  case "$PYV" in 3.11.*|3.12.*) ok "python3 $PYV";; *) warn "python3 $PYV unsupported (need 3.11–3.12)" "Use uv (uv sync --project apps/api --frozen --python 3.12 --extra dev --extra local-models) or install Python 3.11/3.12";; esac
else warn "python3 not found" "Install uv or Python 3.11/3.12 (https://python.org)"; fi
if command -v node >/dev/null 2>&1; then ok "node $(node --version)"; else warn "node not found" "Install Node.js 22+ (https://nodejs.org)"; fi
if command -v npm >/dev/null 2>&1; then ok "npm $(npm --version)"; else warn "npm not found" "Ships with Node.js 22+"; fi
if command -v curl >/dev/null 2>&1; then ok "curl present"; else warn "curl not found" "Install curl (Windows: winget install cURL.cURL) — needed for LLM probes below"; fi

echo "─ Environment file ─"
if [ -f "$ROOT_DIR/.env" ]; then
  ok ".env exists"
  if grep -q "REPLACE_WITH_LONG_RANDOM_SECRET" "$ROOT_DIR/.env" 2>/dev/null; then
    warn "JWT_SECRET is still the placeholder" 'Run: python3 -c "import secrets; print(secrets.token_hex(64))" and paste it as JWT_SECRET in .env'
  else
    ok "JWT_SECRET looks configured"
  fi
else
  warn ".env missing" "Run: cp .env.example .env  (then set JWT_SECRET, see above)"
fi

echo "─ Backend venv ─"
VPY="$ROOT_DIR/apps/api/.venv/bin/python"
if [ ! -x "$VPY" ] && [ -x "$ROOT_DIR/apps/api/.venv/Scripts/python.exe" ]; then
  VPY="$ROOT_DIR/apps/api/.venv/Scripts/python.exe"
elif [ ! -x "$VPY" ] && [ -x "$ROOT_DIR/apps/api/.venv/Scripts/python" ]; then
  VPY="$ROOT_DIR/apps/api/.venv/Scripts/python"
fi
if [ -x "$VPY" ]; then
  ok "apps/api/.venv present ($VPY)"
else
  warn "apps/api/.venv missing" "Run: uv sync --project apps/api --frozen --python 3.12 --extra dev --extra local-models"
fi

echo "─ Embeddings (default provider: onnx, torch-free) ─"
if [ -f "$ROOT_DIR/apps/api/.model_cache/bge-small-en-v1.5.onnx" ]; then
  ok "ONNX embedding model present (onnx provider ready, torch-free)"
elif [ -x "$VPY" ] && "$VPY" -c "import sentence_transformers" 2>/dev/null; then
  ok "torch embedding stack present (huggingface provider ready; run python scripts/setup/bootstrap.py for the default onnx path)"
elif [ ! -x "$VPY" ]; then
  warn "backend venv missing — embedding checks skipped" "Run: uv sync --project apps/api --frozen --python 3.12 --extra dev --extra local-models"
else
  warn "no embedding stack" "Run: apps/api/.venv/bin/python scripts/setup/bootstrap.py  (downloads/exports ONNX weights into apps/api/.model_cache/; needs network once)"
fi
if [ -x "$VPY" ] && "$VPY" "$ROOT_DIR/scripts/setup/ensure_onnx_models.py" --verify >/dev/null 2>&1; then
  ok "ONNX cache verified (embedding + reranker)"
elif [ ! -x "$VPY" ]; then
  echo "  • ONNX verify skipped (no venv yet — see above)"
else
  warn "ONNX cache incomplete" "Run: apps/api/.venv/bin/python scripts/setup/bootstrap.py"
fi

echo "─ Frontend deps ─"
if [ -d "$ROOT_DIR/apps/web/node_modules" ]; then
  ok "apps/web/node_modules present"
else
  warn "apps/web/node_modules missing" "Run: npm --prefix apps/web ci"
fi

echo "─ Services ─"
if (echo > /dev/tcp/localhost/27017) 2>/dev/null; then
  ok "MongoDB reachable on :27017"
else
  warn "MongoDB not reachable on :27017" "macOS: brew tap mongodb/brew && brew services start mongodb-community  |  Linux: sudo systemctl enable --now mongod (no systemd/WSL: sudo service mongod start)  |  Windows: net start MongoDB"
fi
if (echo > /dev/tcp/localhost/11434) 2>/dev/null; then
  echo "  • Ollama detected on :11434 (optional)"
fi
if (echo > /dev/tcp/127.0.0.1/9931) 2>/dev/null; then
  echo "  • llama-server detected on :9931 (optional)"
else
  echo "  • No local LLM on :9931"
fi
if (echo > /dev/tcp/127.0.0.1/8080) 2>/dev/null; then
  if curl -sf http://127.0.0.1:8080/v1/models 2>/dev/null | grep -qi "mlx"; then
    echo "  • MLX server detected on :8080 (Apple Silicon, optional)"
  else
    echo "  • Server detected on :8080"
  fi
else
  echo "  • No MLX server on :8080 — start it with:"
  echo "      ./scripts/servers/start_mlx_server.sh   # reads the model + port from config"
fi
if command -v mlx_lm.server >/dev/null 2>&1; then
  ok "mlx_lm.server installed (Apple Silicon local inference)"
elif python3 -c "import sys,platform; sys.exit(0 if sys.platform=='darwin' and platform.machine()=='arm64' else 1)" 2>/dev/null; then
  echo "  • mlx_lm.server not installed (Apple Silicon only, optional: pip install mlx-lm)"
else
  echo "  • mlx_lm.server not applicable here (Apple Silicon only — this host can't run it)"
fi

echo "─ Ports ─"
# Read from config/ports.yaml (single source of truth) so this script cannot
# drift from `python3 scripts/checks/apply_ports.py`.
_PORTS=$(python3 - "$ROOT_DIR/config/ports.yaml" <<'PYEOF' 2>/dev/null || echo "8000 5173 9931 8080"
import sys, yaml
d = yaml.safe_load(open(sys.argv[1]))["ports"]
print(d["backend"], d["frontend"], d["llamacpp"], d["mlx"])
PYEOF
)
for port in $_PORTS; do
  if (echo > /dev/tcp/localhost/$port) 2>/dev/null; then
    echo "  • :$port already in use (stop the other service or adjust config/ports.yaml)"
  else
    ok "port :$port free"
  fi
done

echo
echo "[setup] $PASS checks passed, $FAIL need attention."
if [ "$FAIL" -eq 0 ]; then
  echo "Next:"
  echo "  1. python3 scripts/serve.py llm start          # boot ONE local model server (or open Llama App)"
  echo "  2. python3 scripts/serve.py                    # starts API (:8000, --workers 1) + web (:5173)"
  echo "  Model weights live in apps/api/.model_cache/ (via scripts/setup/bootstrap.py) — never committed."
fi
exit "$FAIL"
