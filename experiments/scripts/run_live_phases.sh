#!/usr/bin/env bash
# Local scoped live phases (LOCAL-SCOPED-EVAL-PLAN.md), sequential:
#   E4-full (T-Full defaults) -> E6 (recovery 0/1 via fixture runner)
#   -> E2-scoped arms (B1 B2 B3 T-Full-local) -> E3-scoped arms (B2 T-Full-local)
# Prerequisites: detector chain finished (CPU free); MLX weights cached.
# Every phase is checkpointed by its own script, so re-running this file
# resumes rather than repeats. Failures log and CONTINUE to the next phase;
# check markers in output. Stack is restarted per arm (env presets live on
# the server process). One eval user (gate3_lite_setup creds, password
# persisted) is shared across arms so per-item KBs are ingested once.
set -u
cd "$(dirname "$0")/../.." || exit 1
PY="apps/api/.venv/bin/python"
CREDS="${CREDS:-/tmp/trustrag-live-creds.json}"
MLX_PID_FILE="/tmp/trustrag-mlx-live.pid"
export ONNX_INTRA_OP_THREADS=2 ONNX_INTER_OP_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2

log() { echo "[live $(date +%H:%M:%S)] $*"; }

wait_http() { # url attempts
  for _ in $(seq 1 "$2"); do
    code=$(curl -s -m 3 -o /dev/null -w "%{http_code}" "$1" 2>/dev/null || true)
    [ "$code" != "000" ] && [ -n "$code" ] && return 0
    sleep 5
  done
  return 1
}

start_mlx() {
  if curl -s -m 3 http://127.0.0.1:8080/v1/models 2>/dev/null | grep -q "mlx-community"; then
    log "MLX already serving"; return 0
  fi
  log "starting MLX server"
  bash scripts/servers/start_mlx_server.sh >/tmp/trustrag-mlx-live.log 2>&1 &
  echo $! >"$MLX_PID_FILE"
  for _ in $(seq 1 90); do
    curl -s -m 3 http://127.0.0.1:8080/v1/models 2>/dev/null | grep -q "mlx-community" && { log "MLX ready"; return 0; }
    sleep 5
  done
  log "WARNING: MLX not ready after 7.5 min (see /tmp/trustrag-mlx-live.log)"
  return 1
}

preset_exports() { # arm -> export lines
  "$PY" -c "import sys; sys.path.insert(0,'experiments/scripts'); from run_experiment import preset_env; [print(f'export {k}={v}') for k,v in preset_env('$1').items()]"
}

start_stack() { # arm-or-empty
  "$PY" scripts/serve.py stop >/dev/null 2>&1 || true
  sleep 2
  # Clear ALL arm keys first: presets omit some keys (e.g. MAX_CLAIM_RETRIEVALS
  # absent in T-Full), and a stale export would silently leak into the next arm.
  unset VERIFICATION_ENABLED RERANKER_ENABLED RECOVERY_MAX_ATTEMPTS FUSED_DECOMPOSE_VERIFY TEMPORAL_FILTER_ENABLED MAX_CLAIM_RETRIEVALS || true
  if [ -n "${1:-}" ]; then
    log "stack for arm=$1"
    eval "$(preset_exports "$1")"
  else
    log "stack with default env (E4)"
  fi
  AI_PROVIDER=mlx LLM_PROVIDER=mlx "$PY" scripts/serve.py serve --skip-ollama --detach >/tmp/trustrag-stack-live.log 2>&1 || true
  wait_http "http://127.0.0.1:8000/" 36 || log "WARNING: backend not answering yet"
}

setup_creds() {
  if [ ! -f "$CREDS" ]; then
    log "creating eval user + fixture KB ($CREDS)"
    "$PY" experiments/scripts/gate3_lite_setup.py "$CREDS" || log "WARNING: setup failed"
  fi
}

fresh_token() { # prints a live JWT; retry while backend finishes startup (Mongo/ONNX init)
  for _ in $(seq 1 18); do
    tok=$("$PY" -c "
import json, urllib.request
c = json.load(open('$CREDS'))
req = urllib.request.Request('http://127.0.0.1:8000/api/v1/auth/login',
    data=json.dumps({'email': c['email'], 'password': c['password']}).encode(), method='POST')
print(json.loads(urllib.request.urlopen(req, timeout=30).read())['access_token'])
" 2>/dev/null) && [ -n "$tok" ] && { printf '%s' "$tok"; return 0; }
    sleep 15
  done
  return 1
}

start_mlx || exit 1

# --- E4-full live conflict sample (defaults) ---
log "PHASE E4-full"
start_stack ""
setup_creds
"$PY" experiments/scripts/e4_wikicontradict_live.py "$CREDS" 30 || log "PHASE E4 FAILED (see output above)"

# --- E6 recovery sweep on fixture (T-Full@2 already exists from E0) ---
for arm in T-no-recovery T-recovery-1; do
  log "PHASE E6 arm=$arm"
  start_stack "$arm"
  token=$(fresh_token) || { log "PHASE E6 $arm FAILED: login"; continue; }
  kbid=$("$PY" -c "import json; print(json.load(open('$CREDS'))['kb_id'])")
  "$PY" experiments/scripts/run_experiment.py --arm "$arm" -- \
    --kb-id "$kbid" --token "$token" \
    --llm-provider mlx --llm-model mlx-community/Llama-3.2-3B-Instruct-4bit \
    || log "PHASE E6 $arm FAILED (see output above)"
done

# --- E2-scoped generation (KBs ingested under B1, reused by later arms) ---
for arm in B1 B2 B3 T-Full-local; do
  log "PHASE E2 arm=$arm"
  start_stack "$arm"
  export VERIFICATION_ENABLED RERANKER_ENABLED RECOVERY_MAX_ATTEMPTS FUSED_DECOMPOSE_VERIFY TEMPORAL_FILTER_ENABLED 2>/dev/null || true
  "$PY" experiments/scripts/e2_scoped_generation.py "$CREDS" "$arm" 120 \
    || log "PHASE E2 $arm FAILED (see output above)"
done

# --- E3-scoped generation ---
for arm in B2 T-Full-local; do
  log "PHASE E3 arm=$arm"
  start_stack "$arm"
  "$PY" experiments/scripts/e3_scoped_generation.py "$CREDS" "$arm" 100 \
    || log "PHASE E3 $arm FAILED (see output above)"
done

log "ALL LIVE PHASES DONE (check FAILED markers above)"
"$PY" scripts/serve.py stop >/dev/null 2>&1 || true
[ -f "$MLX_PID_FILE" ] && kill "$(cat "$MLX_PID_FILE")" 2>/dev/null || true
