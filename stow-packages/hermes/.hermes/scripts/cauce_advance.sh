#!/usr/bin/env bash
# Cauce + World Conquest port autonomous advance loop — one fresh OpenCode
# session per slice. Two lanes ([game] / [cauce]), one repo per slice.
# Standalone: no Hermes session needed. Stops on "blocked", on a run that
# commits nothing, or at MAX_SLICES.
set -uo pipefail

CAUCE_REPO="$HOME/Documents/SARCTIANN/RUST/cauce"
GAME_REPO="$HOME/Documents/SARCTIANN/RUST/world-conquest-cause"
RUN_DIR="$HOME/.hermes/cache/cauce-advance"
PROMPT="$HOME/.hermes/scripts/cauce_advance_prompt.md"
OPENCODE="$HOME/.opencode/bin/opencode"
MAX_SLICES="${1:-3}"

# Wall-clock budget: the cron runner kills a script that outlives 3600 s, and a
# mid-slice kill leaves the repo dirty. Never start a slice that would overrun
# BUDGET, and cap each slice with a watchdog (macOS has no `timeout`).
START_TS="$(date +%s)"
BUDGET="${CAUCE_BUDGET:-3300}"
SLICE_TIMEOUT="${CAUCE_SLICE_TIMEOUT:-2000}"

# opencode shells out to cargo / bun / git; make sure the tools are findable
export PATH="$HOME/.cargo/bin:$HOME/.bun/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
export BUN15="$HOME/.hermes/tools/bun-1.5.0-darwin-arm64/bun"

mkdir -p "$RUN_DIR"
LOG="$RUN_DIR/run.log"
STATUS="$RUN_DIR/status.txt"
LOCK="$RUN_DIR/.lock"

notify() {
  local title="$1" body="$2"
  /usr/bin/osascript -e "display notification \"${body//\"/\\\"}\" with title \"Cauce\"" 2>/dev/null || true
  echo "$(date '+%Y-%m-%d %H:%M:%S') $title: $body" >>"$LOG"
}

# ---- single instance guard -------------------------------------------------
if ! mkdir "$LOCK" 2>/dev/null; then
  # stale lock older than 5h is cleared
  if [ -n "$(find "$LOCK" -mmin +300 2>/dev/null)" ]; then
    rmdir "$LOCK" 2>/dev/null
    mkdir "$LOCK" 2>/dev/null || exit 0
  else
    exit 0
  fi
fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT

if [ ! -f "$PROMPT" ]; then
  echo "$(date '+%Y-%m-%d %H:%M:%S') prompt missing: $PROMPT" >>"$LOG"
  exit 0
fi

# nothing to do on a dirty tree in either repo (a half-finished manual edit)
for repo in "$CAUCE_REPO" "$GAME_REPO"; do
  if [ -d "$repo/.git" ] && [ -n "$(git -C "$repo" status --short)" ]; then
    echo "dirty tree in $(basename "$repo"), skipping run" >>"$STATUS"
    exit 0
  fi
done

head_of() { git -C "$1" rev-parse HEAD 2>/dev/null || echo none; }

echo "===== $(date '+%Y-%m-%d %H:%M:%S') start (max $MAX_SLICES slices) =====" >>"$LOG"
: >"$STATUS.tmp"
for i in $(seq 1 "$MAX_SLICES"); do
  remaining=$(( BUDGET - ( $(date +%s) - START_TS ) ))
  if [ "$remaining" -lt "$SLICE_TIMEOUT" ]; then
    echo "$(date '+%H:%M:%S') budget spent (${remaining}s left); stopping before slice $i" >>"$STATUS"
    break
  fi
  before_cauce="$(head_of "$CAUCE_REPO")"
  before_game="$(head_of "$GAME_REPO")"
  out="$RUN_DIR/out_$i.txt"
  (
    cd "$CAUCE_REPO" || cd "$HOME"
    exec "$OPENCODE" run --auto --title "cauce-advance-$i" "$(cat "$PROMPT")" >"$out" 2>&1
  ) &
  op_pid=$!
  ( sleep "$SLICE_TIMEOUT"; kill -TERM "$op_pid" 2>/dev/null; sleep 5; kill -KILL "$op_pid" 2>/dev/null ) >/dev/null 2>&1 &
  wd_pid=$!
  wait "$op_pid"
  rc=$?
  kill "$wd_pid" 2>/dev/null || true
  after_cauce="$(head_of "$CAUCE_REPO")"
  after_game="$(head_of "$GAME_REPO")"
  status_line="$(grep -m1 '^ITEM_STATUS:' "$out" || true)"
  slice_line="$(grep -m1 '^SLICE:' "$out" || true)"
  {
    echo "$(date '+%H:%M:%S') run $i rc=$rc $slice_line $status_line"
  } >>"$STATUS"

  if [ "$before_cauce" = "$after_cauce" ] && [ "$before_game" = "$after_game" ]; then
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
    echo "Cauce: $last"
    ;;
esac
