#!/usr/bin/env bash
# mypy ratchet (N-94): mypy was configured but never run, so its error backlog
# was invisible. This runs mypy and fails only when the error count EXCEEDS the
# committed ceiling — the ceiling ratchets down as errors are fixed.
#
# Usage: scripts/checks/typecheck_ratchet.sh [ceiling]
set -uo pipefail
cd "$(dirname "$0")/../../apps/api"

CEILING_FILE="mypy-error-ceiling.txt"
if [ $# -ge 1 ]; then
  CEILING="$1"
else
  CEILING="$(cat "$CEILING_FILE" 2>/dev/null || echo 0)"
fi

# Fail closed: a non-integer ceiling or a missing mypy must never read as PASS.
case "$CEILING" in
  ''|*[!0-9]*)
    echo "FAIL: mypy ceiling is not a non-negative integer: '$CEILING'" >&2
    exit 2
    ;;
esac

PY="${PYTHON:-.venv/bin/python}"
if [ ! -x "$PY" ] && [ -x ".venv/Scripts/python.exe" ]; then
  PY=".venv/Scripts/python.exe"
elif [ ! -x "$PY" ] && [ -x ".venv/Scripts/python" ]; then
  PY=".venv/Scripts/python"
elif [ ! -x "$PY" ]; then
  PY="python3"
fi

if ! "$PY" -c 'import mypy' 2>/dev/null; then
  echo "FAIL: mypy is not available for $PY (refusing to pass blind)" >&2
  exit 2
fi

OUTPUT="$("$PY" -m mypy app/ 2>&1)"
STATUS=$?
COUNT="$(printf '%s\n' "$OUTPUT" | grep -cE '^(app|apps)/.*: error:' || true)"

if [ "$STATUS" -gt 1 ] || { [ "$STATUS" -ne 0 ] && [ "$COUNT" -eq 0 ]; }; then
  printf '%s\n' "$OUTPUT" >&2
  exit "$STATUS"
fi
echo "$OUTPUT" | tail -1
echo "mypy errors: ${COUNT} (ceiling ${CEILING})"

if [ "$COUNT" -gt "$CEILING" ]; then
  echo "FAIL: mypy error count exceeds the committed ceiling."
  echo "Fix errors, or (deliberately) raise $CEILING_FILE."
  exit 1
fi
echo "PASS: no new type errors."
