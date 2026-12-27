#!/usr/bin/env bash
# Delete old transient OpenCode sessions, keeping the newest few.
#
# Usage: opencode_session_cleanup.sh [max_age_days] [keep_newest]
#   max_age_days  delete sessions not updated in the last N days (default 1:
#                 the Cauce/SARC advance loops create a fresh session every tick)
#   keep_newest   always keep this many most-recent sessions (default 2)
#
# Sessions are deleted through the OpenCode CLI (`opencode session delete`),
# which cascades child sessions; the SQLite DB is only read here, plus a
# best-effort VACUUM afterwards to reclaim the freed pages.
# Prints a one-line summary only when something was deleted (cron-friendly).

set -u

DB="$HOME/.local/share/opencode/opencode.db"
CLI="$HOME/.opencode/bin/opencode"
DAYS="${1:-${OPENCODE_SESSION_MAX_AGE_DAYS:-1}}"
KEEP="${2:-2}"

[ -f "$DB" ] || exit 0
[ -x "$CLI" ] || { echo "opencode session cleanup: CLI not found at $CLI"; exit 0; }
command -v sqlite3 >/dev/null 2>&1 || { echo "opencode session cleanup: sqlite3 not found"; exit 0; }

now=$(date +%s)
cutoff=$(( (now - DAYS * 86400) * 1000 ))

rows=$(sqlite3 -readonly -separator '|' "$DB" \
  "SELECT id, time_updated FROM session_v2 ORDER BY time_updated DESC;") || exit 0

deleted=0
kept=0
index=0
while IFS='|' read -r id updated; do
  [ -n "$id" ] || continue
  index=$((index + 1))
  if [ "$index" -le "$KEEP" ] || [ "${updated:-0}" -ge "$cutoff" ]; then
    kept=$((kept + 1))
    continue
  fi
  if "$CLI" session delete "$id" >/dev/null 2>&1; then
    deleted=$((deleted + 1))
  else
    kept=$((kept + 1))
  fi
done <<EOF
$rows
EOF

if [ "$deleted" -gt 0 ]; then
  # Best-effort compaction; ignored when the database is busy.
  sqlite3 "$DB" "PRAGMA busy_timeout=8000; VACUUM;" >/dev/null 2>&1 || true
  size=$(du -h "$DB" 2>/dev/null | cut -f1 | tr -d ' ')
  echo "opencode session cleanup: deleted $deleted, kept $kept (max age ${DAYS}d); database now ${size:-?}"
fi
