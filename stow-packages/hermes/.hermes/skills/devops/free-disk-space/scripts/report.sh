#!/usr/bin/env bash
# Sizes the known build caches on this machine, one line per path:
#   <size>\t<tier>\t<path>
# and closes with one subtotal per tier. Read-only: it never deletes anything.
# Paths that do not exist are skipped.
set -uo pipefail

human() {
  local kb="$1"
  if [ "$kb" -ge 1048576 ]; then
    printf '%sG' "$(((kb + 524288) / 1048576))"
  elif [ "$kb" -ge 1024 ]; then
    printf '%sM' "$(((kb + 512) / 1024))"
  else
    printf '%sK' "$kb"
  fi
}

# tier<TAB>path — safest first.
entries="
1	$HOME/.cache/cargo-target
1	$HOME/Library/Developer/Xcode/DerivedData
2	$HOME/.cargo/registry/cache
2	$HOME/.cargo/registry/src
2	$HOME/.bun/install/cache
2	$HOME/.npm/_cacache
2	$HOME/Library/Caches/ms-playwright
2	$HOME/Library/Caches/ms-playwright-mcp
2	$HOME/Library/Caches/node-gyp
3	$HOME/.cache/opencode
3	$HOME/Library/Caches/zen
3	$HOME/Library/Caches/Google
3	$HOME/Library/Caches/Mozilla
"

t1=0
t2=0
t3=0
while IFS=$'\t' read -r tier path; do
  [ -n "${path:-}" ] || continue
  [ -e "$path" ] || continue
  kb="$(du -sk "$path" 2>/dev/null | cut -f1)"
  [ -n "$kb" ] || continue
  case "$tier" in
    1) t1=$((t1 + kb)) ;;
    2) t2=$((t2 + kb)) ;;
    3) t3=$((t3 + kb)) ;;
  esac
  printf '%s\t%s\t%s\n' "$(human "$kb")" "$tier" "$path"
done <<EOF
$(printf '%s' "$entries" | sed '/^$/d')
EOF

printf '%s\t%s\t%s\n' "$(human "$t1")" t1 'rebuildable offline, no question needed'
printf '%s\t%s\t%s\n' "$(human "$t2")" t2 'rebuildable, costs a re-download'
printf '%s\t%s\t%s\n' "$(human "$t3")" t3 'another app or the running toolchain, ask first'
