# Runner: subagent

Workers are Claude Code subagents the coordinator starts with the Agent tool. Nothing to install.
Trade-off: workers live inside the coordinator's session — the user cannot type to a worker
directly, and they end when the coordinator's session ends (the worktree, commits and result
file remain, so a new worker can pick the brief up).

## available
The Agent tool is listed in this session. If it is not, offer `manual`.

## map
Subagents do not survive a new coordinator session. On session start, every STATUS `## In flight`
row is a worker that is no longer running: check its `<KEY>.result.md` and
`git -C <worktree> log --oneline -5`, then report each as *finished*, or *stopped part-way*
(offer to start a fresh worker on the same brief and worktree).

## start
One Agent call per worker, run in the background:
- `subagent_type`: `coder` if installed, else `general-purpose`
- `model`: the brief's Model line (`sonnet` | `opus`) — always pass it
- `description`: the ticket key
- `prompt`: the worker prompt from SKILL.md §6, plus: "Your working directory is `<W>`. Start
  every shell command with `cd <W> &&` (or use `git -C <W>`), and edit only files under `<W>`.
  You cannot ask the user questions: if you are blocked, write what you need under 'Not verified
  / caveats' in the result file and stop."
- Do **not** pass `isolation: "worktree"` — the worktree already exists (made by
  `new-worker-worktree`, with the environment fixes a bare worktree lacks).

Record the returned agent id/name in STATUS `## In flight`. Start independent workers in one
message so they run at the same time.

## watch
Nothing to set up: a background subagent re-invokes you when it finishes. Do not poll, and never
predict its result before the notification arrives.

## status
Running (no notification yet) or finished (notification arrived). For progress in between, read
`<KEY>.result.md` and `git -C <worktree> log --oneline -5`.

## send
SendMessage to the worker's recorded id/name (it keeps its context). If the worker has already
finished, the message restarts it with that context — fine for a relay or a fix request. If
SendMessage is not available, start a new worker on the same brief with the message added to
the prompt.

## close
Nothing to close once a subagent has finished. To stop a running one, use TaskStop on its id —
only for a worker you started.
