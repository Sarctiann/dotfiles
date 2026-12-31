#!/usr/bin/env bash
# s2e autonomous advance loop — one fresh OpenCode session per plan task.
# Standalone: no Hermes session needed. Stops on "blocked", on "complete", on a run
# that commits nothing, or at MAX_TASKS. Reports to stdout only when a task landed.
set -uo pipefail

REPO="$HOME/Documents/SARCTIANN/RUST/score2ebook"
TOMOS="$HOME/Documents/s2eProjects/computer-systems/tomos"
RUN_DIR="$HOME/.hermes/cache/s2e-advance"
PROMPT="$HOME/.hermes/scripts/s2e_advance_prompt.md"
OPENCODE="$HOME/.opencode/bin/opencode"
# One task per fire: a task (incl. its desktop rebuild) takes ~25 min and the cron
# runner kills a script that outlives its budget. Pass N as $1 to allow more.
MAX_TASKS="${1:-1}"

# Wall-clock budget: the cron runner kills a script that outlives 3600 s, and a
# mid-slice kill leaves the repo dirty. Never start a slice that would overrun
# BUDGET, and cap each slice with a watchdog (macOS has no `timeout`).
START_TS="$(date +%s)"
BUDGET="${S2E_BUDGET:-3300}"
SLICE_TIMEOUT="${S2E_SLICE_TIMEOUT:-2700}"

mkdir -p "$RUN_DIR"
LOG="$RUN_DIR/run.log"
STATUS="$RUN_DIR/status.txt"
LOCK="$RUN_DIR/.lock"

notify() {
  local title="$1" body="$2"
  /usr/bin/osascript -e "display notification \"${body//\"/\\\"}\" with title \"s2e\"" 2>/dev/null || true
  echo "$(date '+%Y-%m-%d %H:%M:%S') $title: $body" >>"$LOG"
}

# Progress = a new commit OR a new/changed .es.S2E sibling. A tomo pass may not touch
# the repo at all: the translation lives in the book project directory.
progress() {
  { git rev-parse HEAD 2>/dev/null; stat -f '%N %z %m' "$TOMOS"/*.es.S2E 2>/dev/null; } | shasum | awk '{print $1}'
}

# ---- single instance guard -------------------------------------------------
if ! mkdir "$LOCK" 2>/dev/null; then
  if [ -n "$(find "$LOCK" -mmin +240 2>/dev/null)" ]; then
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

echo "===== $(date '+%Y-%m-%d %H:%M:%S') start (max $MAX_TASKS tasks) =====" >>"$LOG"
: >"$STATUS"
for i in $(seq 1 "$MAX_TASKS"); do
  remaining=$(( BUDGET - ( $(date +%s) - START_TS ) ))
  if [ "$remaining" -lt "$SLICE_TIMEOUT" ]; then
    echo "$(date '+%H:%M:%S') budget spent (${remaining}s left); stopping before task $i" >>"$STATUS"
    break
  fi
  before="$(progress)"
  out="$RUN_DIR/out_$i.txt"
  echo "$(date '+%H:%M:%S') run $i start (state ${before:0:7})" >>"$STATUS"
  "$OPENCODE" run --auto --title "s2e-book-advance-$i" "$(cat "$PROMPT")" >"$out" 2>&1 &
  op_pid=$!
  ( sleep "$SLICE_TIMEOUT"; kill -TERM "$op_pid" 2>/dev/null; sleep 5; kill -KILL "$op_pid" 2>/dev/null ) >/dev/null 2>&1 &
  wd_pid=$!
  wait "$op_pid"
  rc=$?
  kill "$wd_pid" 2>/dev/null || true
  after="$(progress)"
  status_line="$(grep -m1 '^ITEM_STATUS:' "$out" || true)"
  slice_line="$(grep -m1 '^SLICE:' "$out" || true)"
  echo "$(date '+%H:%M:%S') run $i rc=$rc ${after:0:7} $slice_line $status_line" >>"$STATUS"

  if echo "$status_line" | grep -q '^ITEM_STATUS: complete'; then
    echo "plan complete; stopping" >>"$STATUS"
    break
  fi
  if echo "$status_line" | grep -q '^ITEM_STATUS: blocked'; then
    notify "blocked" "${slice_line:-run $i}"
    break
  fi
  if [ "$before" = "$after" ]; then
    notify "no progress (no commit, no tomo)" "${slice_line:-run $i}"
    echo "no progress in run $i; stopping" >>"$STATUS"
    break
  fi
done

last="$(tail -1 "$STATUS" 2>/dev/null || true)"
notify "advance run finished" "$last"
echo "===== $(date '+%Y-%m-%d %H:%M:%S') done: $last =====" >>"$LOG"

# Report only when a task actually landed (empty stdout = silent tick).
case "$last" in
  *"ITEM_STATUS: done"*)
    echo "s2e: $last"
    ;;
esac
