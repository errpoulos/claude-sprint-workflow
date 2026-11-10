# Runner: herdr

Workers run as agents in their own Herdr tabs. This file layers a workflow on top of Herdr —
Herdr's own skill (`herdr --skill`) is the authority for exact CLI syntax; if a command here
fails, check it there before retrying.

## available
`test "${HERDR_ENV:-}" = 1 && command -v herdr`. If not: say so — the Kit and routing still work,
starting and messaging workers don't. Offer `manual` for this session.

## map
`herdr agent list` and `herdr tab list --workspace "$HERDR_WORKSPACE_ID"`. Match tabs to tickets
using STATUS `## In flight` and tab labels (labels = ticket keys).

## start
One worktree per worker is the topology the user chose for this workflow — that is the explicit
request Herdr's skill requires before creating worktrees.
```bash
herdr tab create --workspace "$HERDR_WORKSPACE_ID" --cwd "$W" --label "<KEY>" --no-focus
# root pane id from .result.root_pane.pane_id
herdr agent start <key-lowercase> --kind claude --pane <root_pane_id> -- --model <sonnet|opus>
herdr agent prompt <key-lowercase> "<worker prompt from SKILL.md §6>" --wait --timeout 180000
```
A `timeout` from `--wait` often still means delivered — confirm with `herdr agent get` before resending.

## watch
Right after each `herdr agent prompt`, start a background wait (Bash `run_in_background: true`):
```bash
herdr agent wait <name> --until done --until blocked --until idle --timeout 14400000
```
It blocks (no polling loop). When it exits you are re-invoked: read the result file /
`herdr agent read`, then report. Never use repeated short-interval `get` calls instead.

## status
`herdr agent get <name>` — trust idle / working / blocked / done.
Raw view when needed: `herdr agent read <name> --source recent-unwrapped --lines 120`.

## send
`herdr agent prompt <name> "<message>" --wait --timeout 120000`. Blocked target → don't force it.

## close
Close only the tab you created for that worker. Resolve pane/agent ids from `herdr` JSON output,
never from assumed names or sidebar order. Don't close or stop panes, tabs, workspaces, or the
server you didn't create unless asked.
