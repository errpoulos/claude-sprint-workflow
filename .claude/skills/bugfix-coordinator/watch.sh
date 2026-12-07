#!/usr/bin/env bash
# Bugfix-coordinator watcher. Run via the Monitor tool (one stdout line = one notification).
# Polls every worker agent in this Herdr workspace (except the coordinator's own pane) and
# prints a line whenever an agent LEAVES "working" or becomes blocked, so the coordinator can report it.
# On start it also prints every worker that is already waiting (blocked/done/idle) so nothing is missed.
# Usage: watch.sh [poll_seconds]
set -u
WS="${HERDR_WORKSPACE_ID:?}"; SELF="${HERDR_PANE_ID:-}"; POLL="${1:-15}"
declare -A prev
first=1
# State survives re-arms: if the last run saved state, resume from it (only real changes are reported,
# including ones that happened while the watcher was down). Delete the file to get the WAITING summary again.
STATE="${XDG_RUNTIME_DIR:-/tmp}/bugfix-watch-$WS.state"
if [ -s "$STATE" ]; then
  while IFS=$'\t' read -r p s; do [ -n "$p" ] && prev[$p]="$s"; done < "$STATE"
  first=0
fi
while true; do
  snap=$(herdr agent list 2>/dev/null | jq -r --arg ws "$WS" --arg self "$SELF" '
    .result.agents[] | select(.workspace_id==$ws and .pane_id!=$self)
    | [.pane_id, (.name // "-"), .agent_status, .terminal_title_stripped] | @tsv' 2>/dev/null) || snap=""
  if [ -z "$snap" ]; then sleep "$POLL"; continue; fi   # transient herdr failure: keep watching
  declare -A seen=()
  while IFS=$'\t' read -r pane name status title; do
    [ -z "$pane" ] || [ "$name" = "-" ] && continue   # only named workers, not chat tabs
    seen[$pane]=1
    old="${prev[$pane]:-}"
    if [ $first = 1 ]; then
      case "$status" in blocked|done|idle) echo "WAITING $name [$title]: $status";; esac
    elif [ "$old" != "$status" ]; then
      case "$status" in
        blocked)          echo "BLOCKED $name [$title]: was $old, needs the user";;
        done|idle|unknown) [ "$old" = "working" ] && echo "STOPPED $name [$title]: working -> $status";;
      esac
    fi
    prev[$pane]="$status"
  done <<< "$snap"
  for p in "${!prev[@]}"; do [ -z "${seen[$p]:-}" ] && { echo "GONE pane $p (agent exited, was ${prev[$p]})"; unset "prev[$p]"; }; done
  unset seen; first=0
  : > "$STATE.tmp"; for p in "${!prev[@]}"; do printf '%s\t%s\n' "$p" "${prev[$p]}" >> "$STATE.tmp"; done; mv "$STATE.tmp" "$STATE"
  sleep "$POLL"
done
