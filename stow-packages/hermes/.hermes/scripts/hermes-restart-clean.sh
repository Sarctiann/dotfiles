#!/usr/bin/env bash
# Pause every cron job, wait for the advance loops to finish, restart the
# gateway, and resume every cron job afterwards.
#
# Usage: hermes-restart-clean.sh [--force]
#   --force   stop the running advance loops now instead of waiting for them
#
# Run it from a terminal OUTSIDE the gateway (the gateway refuses to restart
# itself). It waits for `opencode run` loops to exit, pauses all jobs first so
# no new one can start, restarts the gateway, then re-enables every job that
# was enabled before.
set -uo pipefail

FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

HERMES="${HERMES_BIN:-$HOME/.hermes/hermes-agent/.hermes/bin/hermes}"
JOBS="$HOME/.hermes/cron/jobs.json"

say() { printf '%s %s\n' "$(date '+%H:%M:%S')" "$*"; }

command -v "$HERMES" >/dev/null 2>&1 || { echo "hermes not found at $HERMES"; exit 1; }

# ---- 1. pause every enabled job, remembering which were enabled ------------
paused_ids=()
ids=$(python3 - "$JOBS" <<'PY'
import json, sys
try:
    data = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(0)
jobs = data if isinstance(data, list) else (data.get("jobs") or list(data.values()))
for job in jobs:
    if job.get("enabled"):
        print(job.get("id") or job.get("job_id") or "")
PY
)
for id in $ids; do
  [ -n "$id" ] || continue
  if "$HERMES" cron pause "$id" >/dev/null 2>&1; then
    paused_ids+=("$id")
    say "paused $id"
  fi
done
say "paused ${#paused_ids[@]} job(s)"

# ---- 2. wait for the running loops (or stop them with --force) -------------
if [ "$FORCE" = 1 ]; then
  pkill -TERM -f 'opencode/bin/opencode run --auto --title (sarc|cauce|s2e)-advance' 2>/dev/null || true
  sleep 3
  pkill -KILL -f 'opencode/bin/opencode run --auto --title (sarc|cauce|s2e)-advance' 2>/dev/null || true
  pkill -TERM -f '_advance\.sh' 2>/dev/null || true
  sleep 2
fi
for _ in $(seq 1 720); do   # up to ~2 h, polling every 10 s
  if ! pgrep -f 'opencode/bin/opencode run --auto --title (sarc|cauce|s2e)-advance' >/dev/null 2>&1; then
    break
  fi
  sleep 10
done
say "advance loops idle"

# ---- 3. restart the gateway ------------------------------------------------
say "restarting gateway"
if ! "$HERMES" gateway restart >/dev/null 2>&1; then
  say "gateway restart did not return 0; check: hermes gateway status"
fi

# wait for the gateway to come back and the cron ticker to be alive
for _ in $(seq 1 60); do
  if "$HERMES" gateway status >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
sleep 3
say "gateway up"

# ---- 4. resume the jobs that were paused ----------------------------------
for id in "${paused_ids[@]}"; do
  "$HERMES" cron resume "$id" >/dev/null 2>&1 && say "resumed $id" || say "resume FAILED for $id"
done
say "done: ${#paused_ids[@]} job(s) resumed"
