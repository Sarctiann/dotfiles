#!/usr/bin/env bash
# SARC autonomous advance loop — one fresh OpenCode session per slice.
# Standalone: no Hermes session needed. Stops on "blocked", on a run that
# commits nothing, or at MAX_SLICES.
set -uo pipefail

REPO="$HOME/Documents/SARCTIANN/SARCLANG/sarclang"
RUN_DIR="$HOME/.hermes/cache/sarc-advance"
PROMPT="$HOME/.hermes/scripts/sarc_advance_prompt.md"
OPENCODE="$HOME/.opencode/bin/opencode"
MAX_SLICES="${1:-6}"

# Wall-clock budget: the cron runner kills a script that outlives 3600 s, and a
# mid-slice kill leaves the repo dirty. Never start a slice that would overrun
# BUDGET, and cap each slice with a watchdog (macOS has no `timeout`).
START_TS="$(date +%s)"
BUDGET="${SARC_BUDGET:-3300}"
SLICE_TIMEOUT="${SARC_SLICE_TIMEOUT:-2000}"

mkdir -p "$RUN_DIR"
LOG="$RUN_DIR/run.log"
STATUS="$RUN_DIR/status.txt"
LOCK="$RUN_DIR/.lock"

notify() {
  local title="$1" body="$2"
  /usr/bin/osascript -e "display notification \"${body//\"/\\\"}\" with title \"SARC\"" 2>/dev/null || true
  echo "$(date '+%Y-%m-%d %H:%M:%S') $title: $body" >>"$LOG"
}

# ---- single instance guard -------------------------------------------------
if ! mkdir "$LOCK" 2>/dev/null; then
  # stale lock older than 3h is cleared
  if [ -n "$(find "$LOCK" -mmin +180 2>/dev/null)" ]; then
    rmdir "$LOCK" 2>/dev/null
    mkdir "$LOCK" 2>/dev/null || exit 0
  else
    exit 0
  fi
fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT

cd "$REPO" || exit 0

# nothing to do on a dirty tree (a half-finished manual edit)
if [ -n "$(git status --short)" ]; then
  echo "dirty tree, skipping run" >>"$STATUS"
  exit 0
fi

echo "===== $(date '+%Y-%m-%d %H:%M:%S') start (max $MAX_SLICES slices) =====" >>"$LOG"
: >"$STATUS.tmp"
for i in $(seq 1 "$MAX_SLICES"); do
  remaining=$(( BUDGET - ( $(date +%s) - START_TS ) ))
  if [ "$remaining" -lt "$SLICE_TIMEOUT" ]; then
    echo "$(date '+%H:%M:%S') budget spent (${remaining}s left); stopping before slice $i" >>"$STATUS"
    break
  fi
  before="$(git rev-parse HEAD)"
  out="$RUN_DIR/out_$i.txt"
  "$OPENCODE" run --auto --title "sarc-advance-$i" "$(cat "$PROMPT")" >"$out" 2>&1 &
  op_pid=$!
  ( sleep "$SLICE_TIMEOUT"; kill -TERM "$op_pid" 2>/dev/null; sleep 5; kill -KILL "$op_pid" 2>/dev/null ) >/dev/null 2>&1 &
  wd_pid=$!
  wait "$op_pid"
  rc=$?
  kill "$wd_pid" 2>/dev/null || true
  after="$(git rev-parse HEAD)"
  status_line="$(grep -m1 '^ITEM_STATUS:' "$out" || true)"
  slice_line="$(grep -m1 '^SLICE:' "$out" || true)"
  {
    echo "$(date '+%H:%M:%S') run $i rc=$rc $slice_line $status_line"
  } >>"$STATUS"

  if [ "$before" = "$after" ]; then
    notify "slice did not commit" "${slice_line:-run $i}"
    echo "no commit in run $i; stopping" >>"$STATUS"
    break
  fi
  if echo "$status_line" | grep -q '^ITEM_STATUS: blocked'; then
    notify "blocked" "${slice_line:-run $i}"
    break
  fi
done

last="$(tail -1 "$STATUS" 2>/dev/null || true)"
notify "advance run finished" "$last"
echo "===== $(date '+%Y-%m-%d %H:%M:%S') done: $last =====" >>"$LOG"

# Report only when something actually landed (empty stdout = silent tick).
case "$last" in
  *"ITEM_STATUS: done"*)
    echo "SARC: $last"
    ;;
esac
