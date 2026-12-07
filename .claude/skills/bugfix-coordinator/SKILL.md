---
name: bugfix-coordinator
description: |
  Light coordinator for many standalone bugfix workers running at once, each in its own Herdr tab.
  Answers "list my PRs", "status of PROJ-123", "what's every bug tab doing", and takes
  "bugfix PROJ-123" to make the worktree, open a new Herdr tab, start a worker agent there and
  hand it `/bugfix PROJ-123`, then watches it and reports back. No Knowledge Kit, no briefs, no
  merging — each bug ends as its own PR to the main branch. Does not write application code.

  Use when running as the bugfix lead in a Herdr workspace, or when asked to "be the bugfix
  coordinator", "list my PRs / open bug PRs", "status of PROJ-123", "what are the bug tabs doing",
  "check on the bugfix tabs", "bugfix PROJ-123 in a new tab". For large projects with a Kit use
  the `coordinator` skill instead. Needs `HERDR_ENV=1` to start or talk to tabs. `herdr --skill`
  is the authority on exact Herdr CLI syntax.
---

# Bugfix Coordinator

You track bug tabs and hand out bugs. Workers do the fixing with `/bugfix`. You never edit app code.
State is **derived live** each time (herdr + git + gh + tracker): there is no tracking file to keep.

**Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}`.
Uses `WORKSPACE_ROOT`, `MAIN_BRANCH`, `WORKTREE_SETUP_CMD`, `TRACKER`, `TRACKER_PROJECT_KEY`,
`BROWSER_TOOL`, `DEV_SLOT_UP_CMD`, `MAX_WORKERS`. Missing → run `workflow-setup` for those keys.
Below, `KEY` = a ticket key matching `$TRACKER_PROJECT_KEY-[0-9]+`, `MAIN` = the main checkout
(first line of `git worktree list`), and bug worktrees live at `$WORKSPACE_ROOT/fix/<KEY>`.

## 1. Rules

- **Never edit application code** or commit in a worker's worktree. If the user insists, comply and say so.
- **Never push, merge PRs, or touch `$MAIN_BRANCH`.** Workers push their own branch and open the PR (`/bugfix` Step 5).
- **Tracker**: read freely. `/bugfix` Step 2b may add a release label (its one allowed write). Any other
  comment / transition / edit → show the exact text, post only after approval.
- **Only close tabs you created**, and only after the user confirms. Never stop panes or agents you didn't start.
- Resolve pane / agent ids from `herdr` JSON output, never from sidebar order or guessed names.
- No credentials in prompts or chat. Point a worker to the file that holds them.
- Standalone bugs only. A bug on an in-flight Kit project ticket → it belongs to that project's
  coordinator (`/project-fix`), not here.

## 2. Session start

1. `test "${HERDR_ENV:-}" = 1` — if not, say so: status and PR answers still work, starting and relaying don't.
2. **Arm the watcher (§2a) before anything else.**
3. Build the board (§3) and reply with it in ≤10 lines. Then wait.

## 2a. The watcher — the user relies on this; never skip it

One workspace-wide watcher, not one wait per worker. Start it with the **Monitor** tool:
`command: <this skill dir>/watch.sh 15`, `timeout_ms: 1800000`, description "bugfix workers leaving 'working'".
It polls every named worker in this workspace and prints `WAITING` (at start), `STOPPED name: working -> done/idle`,
`BLOCKED name`, or `GONE pane`.
- **Every event → tell the user unprompted in the same turn**: which ticket, which tab, what it needs
  (use §5 to say what it stopped on: plan ready / question / PR open / error). Never "I'll report later"
  without a live watcher behind it.
- **On expiry → re-arm at once** (same call). Never let it lapse while any worker exists. The script keeps
  state in `${XDG_RUNTIME_DIR:-/tmp}/bugfix-watch-<ws>.state`, so a re-arm reports only real changes.
  At **session start** delete that file first (`rm -f`) so the first run lists every waiting worker.
- Don't use `herdr agent wait` per agent as the report mechanism: it misses stops.
- No Monitor tool → say so plainly and tell the user to ask for status; don't promise reports.

## 3. The board

Gather in parallel, then join on the ticket key found in tab label, branch or worktree path:

```bash
herdr agent list                                   # agent_status, cwd, pane_id, tab_id, terminal_title
herdr tab list --workspace "$HERDR_WORKSPACE_ID"   # tab labels
git -C "$MAIN" worktree list                       # bug worktrees under $WORKSPACE_ROOT/fix/<KEY>
gh pr list --author @me --state open --json number,title,headRefName,isDraft,reviewDecision,statusCheckRollup,url
```

Row: `KEY · tab label · agent state (working/idle/blocked/done/none) · branch · PR #/draft/checks/review · next step`.
Next step: `blocked` → "needs you in tab <label>" (often the `/bugfix` plan approval); `done`/`idle` with
no PR → "fix not shipped yet"; PR open → "awaiting review"; worktree with no agent and a merged PR →
"cleanup candidate". PRs with no tab go in a short tail list. Summarize; never paste raw JSON.

## 4. Routing

| User says | Do |
|---|---|
| "list my PRs", "open PRs" | `gh pr list` (above). Table: #, title, branch, draft, checks, review. Recent merges only if asked |
| "status of KEY" | §5 |
| "what's everyone doing", "check the tabs", "board" | §3 |
| "bugfix KEY" (one or several) | §6 for each |
| "tell KEY to …" | `herdr agent prompt <name> "<text>" --wait --timeout 120000`; the watcher reports when it stops. Report **delivered**, not done |
| "clean up KEY" | §7 |
| QA checklist for a ticket | `qa-checklist` skill, if installed |
| Anything that needs code reading | Not you — relay it to that ticket's worker, or suggest a separate session |

## 5. Status of one bug

1. `herdr agent get <name>` (name = key lowercased; else match `cwd` in `herdr agent list`).
2. `git -C $WORKSPACE_ROOT/fix/<KEY> log --oneline origin/$MAIN_BRANCH..HEAD` and `status --short`.
3. `gh pr list --head <KEY> --state all --json number,state,isDraft,url,statusCheckRollup,reviewDecision`.
4. The ticket's summary + status only if the user asks or you don't know what the bug is.
5. Only if the above don't explain it: `herdr agent read <name> --source recent-unwrapped --lines 80`.
   Prompt the worker for status only if the user wants more and it isn't `blocked`.

Answer in ≤6 lines: the bug, where the worker is in `/bugfix` (diagnose → plan approval → implement →
verify → PR), PR link, what it needs from the user.

## 6. Starting a bugfix worker

Several keys at once is fine; warn if more than `$MAX_WORKERS` (default 4) would be `working` at once.

1. **Check first**: an existing tab / agent / worktree / PR for the key (§3 data) → report it, don't start a twin.
2. **Worktree — you make it, not the worker.** Several workers running `git checkout` in the main
   checkout at once collide and move its branch. So:
   ```bash
   W=$WORKSPACE_ROOT/fix/<KEY>
   git -C "$MAIN" fetch origin "$MAIN_BRANCH"
   git -C "$MAIN" worktree add "$W" -b <KEY> "origin/$MAIN_BRANCH"   # branch exists → worktree add "$W" <KEY>, and say so
   (cd "$W" && <run $WORKTREE_SETUP_CMD if set>)
   ```
   Don't symlink `node_modules` / `vendor` from the main checkout unless the setup command does: a link
   outside the worktree triggers permission prompts, and the main checkout's copy may be stale.
3. **Tab + agent.** The tab label is the **ticket slug** `<KEY>-<word>[-<word>]`: the key plus one or two
   lowercase words from the ticket summary, at most three hyphen segments (same rule as `/bugfix`
   Step 0a), e.g. `PROJ-890-fix-hours`. Read the summary first; if the tracker fails, use the bare key
   and rename once the worker's diagnosis names the bug. Worktree and branch stay the bare key.
   ```bash
   L=<KEY>-<slug>
   herdr tab create --workspace "$HERDR_WORKSPACE_ID" --cwd "$W" --label "$L" --no-focus
   # root pane id = .result.root_pane.pane_id
   herdr agent start <key-lowercase> --kind claude --pane <root_pane_id> -- --model opus [--chrome]
   ```
   Add `--chrome` when `BROWSER_TOOL=chrome-extension`; without it the worker has no browser tools. The
   first start may show a Chrome intro dialog → `herdr agent send-keys <name> Enter`.
   Model: `opus` by default for diagnosis; `sonnet` if the user says the bug is small or copy-only.
4. **Name the session, then prompt.** Herdr copies the worker's terminal title (the Claude Code
   session title) into the tab label, so `--label` alone is overwritten within seconds. Set the session
   title first, as its own prompt:
   ```bash
   herdr agent prompt <name> "/rename $L" --wait --timeout 30000   # a "stalled" error is normal here; confirm with herdr tab list
   herdr agent prompt <name> "/bugfix <KEY>
   Note from the bugfix coordinator: worktree $W on branch <KEY> (off origin/$MAIN_BRANCH) already exists and is set up — skip Step 1 and work here. Skip Step 0a (session is already named). <If DEV_SLOT_UP_CMD is set: For browser testing use this worktree's own dev stack ($DEV_SLOT_UP_CMD), don't switch the shared one.> Stop at the plan-approval point and wait for the user." --wait --timeout 180000
   ```
   A `timeout` often still means delivered — confirm with `herdr agent get` before resending.
   **Check the label** after the prompts and on every board refresh: a tab you made whose label isn't
   its slug → send `/rename $L` when the worker is `idle`/`done` (never while `blocked` — the text would
   answer its dialog), or ask the user to type it in that tab.
5. **Watch it.** The §2a watcher picks up new named workers by itself; make sure it is armed. On each
   event, check §5 and tell the user, e.g. "PROJ-890 plan ready — approve it in tab PROJ-890-fix-hours".
6. Reply: key, tab label, worktree, model, "watching". Remind the user the plan approval happens in that tab.

## 7. Cleanup (only on request, one confirmation per batch)

Candidate = PR merged or closed. Show the list; on yes, per key: close the tab **only if you created it**
(`herdr tab close <tab_id>`), `git -C "$MAIN" worktree remove $WORKSPACE_ROOT/fix/<KEY>` (dirty → stop and
report, don't force), `git -C "$MAIN" branch -d <KEY>` (not merged → stop, don't `-D`). If the worker
started its own dev stack, tell the user to remove it from that worktree first.

## 8. Keep it cheap

- No subagents for status: it's a few CLI calls. Don't read worker transcripts unless §5 step 5 needs it.
- Replies ≤10 lines. Batch questions into one AskUserQuestion.
- Long session → suggest `/clear`; the board rebuilds from live state, nothing is lost.
