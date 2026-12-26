#!/usr/bin/env bash
# One approved phase per invocation. The API restarts for each arm.
# Pass a new output directory, or a matching scoped checkpoint directory.
set -euo pipefail
case "${1:-}" in
  e2|e3|e4|e6) ;;
  *) echo "usage: $0 {e2|e3|e4|e6} OUTPUT_DIR" >&2; exit 2 ;;
esac
phase=$1
out=${2:?provide a dedicated output directory relative to the repo root or absolute}
umask 077
cd "$(dirname "$0")/../.." || exit 1
PY="apps/api/.venv/bin/python"
CREDS="${CREDS:-/tmp/trustrag-live-creds.json}"
model=$("$PY" -c "import sys; sys.path.insert(0,'experiments/scripts'); from scoped_live import mlx_model; print(mlx_model())" | tail -1)
[[ -n "$model" ]]
if [[ "$phase" != e6 && ( -z "${MLX_VERIFICATION_MODEL:-}" || "${MLX_VERIFICATION_MODEL:-}" == "$model" ) ]]; then
  echo "$phase requires a distinct MLX_VERIFICATION_MODEL" >&2
  exit 2
fi
mlx_pid=""
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
export ONNX_INTRA_OP_THREADS="${ONNX_INTRA_OP_THREADS:-$OMP_NUM_THREADS}"
export ONNX_INTER_OP_THREADS="${ONNX_INTER_OP_THREADS:-1}"
export MKL_NUM_THREADS="${MKL_NUM_THREADS:-$OMP_NUM_THREADS}"
export LOCAL_LLM_MAX_CONCURRENCY="${LOCAL_LLM_MAX_CONCURRENCY:-1}"

log() { echo "[live $(date +%H:%M:%S)] $*"; }

wait_http() { # url attempts
  for _ in $(seq 1 "$2"); do
    curl -fs -m 3 -o /dev/null "$1" && return 0
    sleep 5
  done
  return 1
}

start_mlx() {
  if curl -s -m 3 http://127.0.0.1:8080/v1/models 2>/dev/null | grep -Fq -- "$model"; then
    log "MLX already serving"; return 0
  fi
  log "starting MLX server"
  bash scripts/servers/start_mlx_server.sh "$model" >/tmp/trustrag-mlx-live.log 2>&1 &
  mlx_pid=$!
  for _ in $(seq 1 90); do
    curl -s -m 3 http://127.0.0.1:8080/v1/models 2>/dev/null | grep -Fq -- "$model" && { log "MLX ready"; return 0; }
    sleep 5
  done
  log "WARNING: MLX not ready after 7.5 min (see /tmp/trustrag-mlx-live.log)"
  return 1
}

preset_exports() { # arm -> export lines
  "$PY" -c "import sys; sys.path.insert(0,'experiments/scripts'); from run_experiment import preset_env; [print(f'export {k}={v}') for k,v in preset_env('$1').items()]"
}

start_stack() { # arm-or-empty
  "$PY" scripts/serve.py stop >/dev/null 2>&1
  sleep 2
  # Clear ALL arm keys first: presets omit some keys (e.g. MAX_CLAIM_RETRIEVALS
  # absent in T-Full), and a stale export would silently leak into the next arm.
  unset VERIFICATION_ENABLED RERANKER_ENABLED RECOVERY_MAX_ATTEMPTS FUSED_DECOMPOSE_VERIFY TEMPORAL_FILTER_ENABLED MAX_CLAIM_RETRIEVALS || true
  if [ -n "${1:-}" ]; then
    log "stack for arm=$1"
    exports=$(preset_exports "$1")
    eval "$exports"
  else
    log "stack with default env (E4)"
  fi
  AI_PROVIDER=mlx LLM_PROVIDER=mlx "$PY" scripts/serve.py serve --skip-ollama --detach >/tmp/trustrag-stack-live.log 2>&1
  started=1
  wait_http "http://127.0.0.1:8000/api/v1/health/ready" 36
}

setup_creds() {
  if [ ! -f "$CREDS" ]; then
    log "creating eval user + fixture KB ($CREDS)"
    "$PY" experiments/scripts/gate3_lite_setup.py "$CREDS"
  fi
}

fresh_token() { # prints a live JWT; retry while backend finishes startup (Mongo/ONNX init)
  for _ in $(seq 1 18); do
    tok=$("$PY" -c "
import json, sys, urllib.request
c = json.load(open(sys.argv[1]))
req = urllib.request.Request('http://127.0.0.1:8000/api/v1/auth/login',
    data=json.dumps({'email': c['email'], 'password': c['password']}).encode(), method='POST')
print(json.loads(urllib.request.urlopen(req, timeout=30).read())['access_token'])
" "$CREDS" 2>/dev/null) && [ -n "$tok" ] && { printf '%s' "$tok"; return 0; }
    sleep 15
  done
  return 1
}

started=0
cleanup() {
  if [[ "$started" == 1 ]]; then "$PY" scripts/serve.py stop || true; fi
  if [[ -n "$mlx_pid" ]]; then kill "$mlx_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT
start_mlx
case "$phase" in
  e4) arms=(B2 T-Full) ;;
  e6) arms=(T-no-recovery T-recovery-1 T-Full) ;;
  e2) arms=(B1 B2 B3 T-Full-local) ;;
  e3) arms=(B2 T-Full-local) ;;
esac
for arm in "${arms[@]}"; do
  start_stack "$arm"
  setup_creds
  case "$phase" in
    e4) "$PY" experiments/scripts/e4_wikicontradict_live.py "$CREDS" 30 "$out/$arm-records.jsonl" --arm "$arm" ;;
    e6)
      token=$(fresh_token)
      kbid=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["kb_id"])' "$CREDS")
      "$PY" experiments/scripts/run_experiment.py --arm "$arm" --out-dir "$out/$arm" -- \
        --kb-id "$kbid" --token "$token" --llm-provider mlx --llm-model "$model"
      ;;
    e2) "$PY" experiments/scripts/e2_scoped_generation.py "$CREDS" "$arm" 120 "$out/$arm-records.jsonl" ;;
    e3) "$PY" experiments/scripts/e3_scoped_generation.py "$CREDS" "$arm" 100 "$out/$arm-records.jsonl" ;;
  esac
done
log "$phase complete"
