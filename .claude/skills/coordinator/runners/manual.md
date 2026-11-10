# Runner: manual

The user starts and talks to each worker session themselves (a terminal tab, an IDE panel, any
tool). The coordinator never controls a worker; it hands over prompts and reads files. Works
everywhere, with any terminal or multiplexer.

## available
Always.

## map
Ask nothing. Workers = STATUS `## In flight` rows. For each, read `<KEY>.result.md` and
`git -C <worktree> log --oneline -5` to see where it stands.

## start
Print one copy-paste block per worker and stop there:
```
cd <W> && claude --model <sonnet|opus>
```
```
<worker prompt from SKILL.md §6>
```
Tell the user in one line: open a new session with the first block, paste the second. Record the
worker in STATUS `## In flight` as `manual:<KEY>`.

## watch
You cannot be notified. Say so once: "Tell me when <KEY> is done or stuck." Meanwhile, each time
the user comes back to you, cheaply check every in-flight worker (`<KEY>.result.md` filled in?
new commits?) and report any that finished — unprompted.

## status
From files only: result file empty + no commits → not started; commits, result empty → working;
result file filled → done (or blocked, if it says so). Say that this is inferred, not live.

## send
Print the message as a copy-paste block and ask the user to paste it into that worker's session.
Report it as **handed to you**, not delivered. Brief updates (a new line under "Read first") are
still written by you, so a worker that re-reads its brief sees them.

## close
Tell the user the worker session for `<KEY>` can be closed. Never kill processes or close
terminals yourself.
