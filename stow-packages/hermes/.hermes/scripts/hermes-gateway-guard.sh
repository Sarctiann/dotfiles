#!/bin/bash
# hermes-gateway-guard — keep the shared Hermes gateway running the code in the
# local checkout (~/.hermes/hermes-agent) instead of the stock agent that ships
# bundled inside /Applications/Hermes Agent.app.
#
# Why: the packaged desktop app is self-contained ("bundled apps use their
# included backend"). Opening it makes its own bundled `hermes gateway restart`,
# which rewrites ~/Library/LaunchAgents/ai.hermes.gateway.plist to the app's
# bundled agent and restarts the shared gateway on that older code — the local
# checkout patches (iris skin avatar, voice playback gain, ...) vanish from the
# TUI, Discord and the app until the gateway is restarted from the checkout.
#
# This loop checks every ~30 s and, only when the gateway is running other code
# or the launchd service points outside the checkout, asks the checkout's own
# CLI to regenerate the service and restart gracefully. Cooldown prevents loops.
#
# Usage:
#   hermes-gateway-guard.sh            normal guarded check (what launchd runs)
#   hermes-gateway-guard.sh --check    report only, never restart
#   hermes-gateway-guard.sh --install  write the LaunchAgent and load it

set -u

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
CHECKOUT="$HERMES_HOME/hermes-agent"
HERMES_BIN="$CHECKOUT/.hermes/bin/hermes"
STATE="$HERMES_HOME/gateway_state.json"
PLIST="$HOME/Library/LaunchAgents/ai.hermes.gateway.plist"
GUARD_PLIST="$HOME/Library/LaunchAgents/ai.hermes.gateway-guard.plist"
LABEL="ai.hermes.gateway-guard"
LOG="$HERMES_HOME/logs/gateway-guard.log"
STAMP="$HERMES_HOME/.gateway-guard-restart"
COOLDOWN=180
INTERVAL=30

log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG" 2>/dev/null; }

install_guard() {
  mkdir -p "$(dirname "$GUARD_PLIST")" "$(dirname "$LOG")"
  cat > "$GUARD_PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${LABEL}</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>${HERMES_HOME}/scripts/hermes-gateway-guard.sh</string>
    </array>
    <key>StartInterval</key>
    <integer>${INTERVAL}</integer>
    <key>RunAtLoad</key>
    <false/>
    <key>EnvironmentVariables</key>
    <dict>
        <key>HERMES_HOME</key>
        <string>${HERMES_HOME}</string>
        <key>PATH</key>
        <string>${HOME}/.local/bin:${CHECKOUT}/.hermes/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
    </dict>
    <key>StandardOutPath</key>
    <string>${LOG}</string>
    <key>StandardErrorPath</key>
    <string>${LOG}</string>
</dict>
</plist>
PLIST
  launchctl bootout "gui/$(id -u)/${LABEL}" >/dev/null 2>&1
  launchctl bootstrap "gui/$(id -u)" "$GUARD_PLIST" || { log "failed to load $GUARD_PLIST"; exit 1; }
  log "guard installed (${LABEL}, every ${INTERVAL}s)"
  echo "guard installed: $GUARD_PLIST"
}

case "${1:-}" in
  --install) install_guard; exit 0 ;;
esac

CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

[ -x "$HERMES_BIN" ] && [ -f "$STATE" ] || exit 0

want="$(git -C "$CHECKOUT" rev-parse HEAD 2>/dev/null)"
[ -n "$want" ] || exit 0

pid="$(sed -n 's/.*"pid": *\([0-9][0-9]*\).*/\1/p' "$STATE")"
running="$(sed -n 's/.*"code_sha": *"\([0-9a-fA-F]*\)".*/\1/p' "$STATE")"
[ -n "$pid" ] || exit 0
kill -0 "$pid" 2>/dev/null || exit 0

want_lc="$(printf '%s' "$want" | tr 'A-F' 'a-f')"
running_lc="$(printf '%s' "$running" | tr 'A-F' 'a-f')"

reason=""
if [ -n "$running_lc" ] && [ "$running_lc" != "$want_lc" ]; then
  reason="gateway pid $pid runs ${running:0:12}, checkout is ${want:0:12}"
fi
if [ -f "$PLIST" ] && ! grep -qF "$HERMES_BIN" "$PLIST"; then
  reason="${reason:+$reason; }launchd service points outside the checkout"
fi

[ -n "$reason" ] || exit 0

if [ "$CHECK_ONLY" = "1" ]; then
  printf 'would repair: %s\n' "$reason"
  exit 0
fi

now="$(date +%s)"
if [ -f "$STAMP" ]; then
  last="$(cat "$STAMP" 2>/dev/null)"
  case "$last" in
    ''|*[!0-9]*) ;;
    *) [ $(( now - last )) -lt "$COOLDOWN" ] && exit 0 ;;
  esac
fi
printf '%s\n' "$now" > "$STAMP"

log "repairing: $reason"
# The checkout's CLI regenerates the launchd service (pointing back at the
# checkout) and asks the running gateway to restart gracefully.
PATH="$HOME/.local/bin:$CHECKOUT/.hermes/bin:$CHECKOUT/node_modules/.bin:$PATH" \
  HERMES_HOME="$HERMES_HOME" "$HERMES_BIN" gateway restart --yes >> "$LOG" 2>&1 </dev/null \
  || log "repair command failed (exit $?)"
exit 0
