# The coordinator workflow

How to run a large, multi-ticket project with one lead agent (the **coordinator**), several worker agents,
and a small set of files (the **Project Knowledge Kit**) that holds everything the project knows.

Use it when a project is too big for one epic worktree and one session: many tickets, changing
requirements, answers arriving from several people over weeks. For ordinary sprint work, the
sprint commands in the [README](../README.md) (`/sprint-init`, `/epic`, `/ticket`) are lighter.

The files: `.claude/skills/{coordinator,project-kit,workflow-setup}`, the commands named below
in `.claude/commands/`, and the helper agents in `.claude/agents/`.

## The idea in five lines

1. Everything the project knows lives in the **Kit** — not in chat, not in memory, not in side docs.
2. Every new fact enters the Kit through one door: **`/intake`**.
3. Work is handed out as a **brief**: one frozen, self-contained work order per ticket.
4. **Workers** write code in their own worktrees and report in a result file. The **coordinator**
   never writes application code; it routes, briefs, relays, merges and keeps the Kit true.
5. Every session ends with **`/checkpoint`**, so the next one starts from the Kit, not from a
   long conversation.

## The pieces

| Piece | What it is | Page |
|---|---|---|
| Kit | `PROJECT.md`, `STATUS.md`, `DECISIONS.md`, `QUESTIONS.md`, `RELEASE-CHECKLIST.md`, `brd/`, `briefs/`, `log/` in its own git repo under `$KITS_DIR/<project-branch>/` | `project-kit` skill |
| Coordinator | The lead session. Loads the `coordinator` skill | this page |
| Workers | One per ticket, each in its own worktree and branch | this page |
| Helper agents | `librarian` (Kit bookkeeping), `brd-analyst` (requirements doc → markdown + diff), `conflict-checker` (new fact vs. existing decisions), `scribe` (messy notes → items), `verifier` (browser checks), `pr-reviewer` (code review) | `.claude/agents/` |
| Bugfix coordinator | A lighter lead for many standalone bugs at once: one Herdr tab + worktree + `/bugfix` worker per bug, no Kit | [below](#standalone-bugs-the-bugfix-coordinator) |
| Config | Your paths, URLs, branch names and tool choices | `workflow-setup` skill |

## One-time setup

1. Copy `.claude/` into your Claude Code config dir (`~/.claude/`), as for the sprint workflow.
2. In a checkout of your project, ask Claude to "set up the workflow". The `workflow-setup`
   skill reads what it can from the repo (and from the sprint workflow's `CLAUDE.md` values, if
   you filled those in), asks the rest in one batch, and writes
   `~/.config/claude-sprint-workflow/config.env`. You can skip this: the first command that
   needs a value runs the setup for just that value.

The config holds paths, URLs, branch names, commands and tool choices — never secrets. Keys are
listed in [`config.example.env`](../.claude/skills/workflow-setup/config.example.env). The ones
that matter most:

| Key | What it is |
|---|---|
| `WORKSPACE_ROOT`, `KITS_DIR` | Where worktrees and Kits go |
| `MAIN_BRANCH` | The release branch nobody commits to directly |
| `WORKTREE_SETUP_CMD` | What makes a fresh worktree runnable (install deps, copy local env files) |
| `DEV_URL`, `DEV_LOGIN` | The local site agents test against, and how to sign in without secrets in chat |
| `DEV_SERVER_CHECK_CMD`, `DEV_SERVER_SWITCH_CMD` | Only if one dev server serves one worktree at a time. Empty = each worktree runs its own |
| `DEV_SLOT_UP_CMD`, `DEV_SLOT_URL_CMD`, `DEV_SLOT_LOGIN_CMD` | Optional, with a shared server: start a worktree's own dev stack, print its URL and a sign-in URL. Lets verifiers run side by side |
| `TRACKER` | `jira`, `linear`, `github` or `none` |
| `QA_BRANCH` | Branch whose push deploys to QA. Empty = no `/deploy-qa` |
| `BROWSER_TOOL` | How agents drive a browser |
| `AGENT_RUNNER` | How workers run — see below |

### Choosing a runner

`AGENT_RUNNER` decides how the coordinator runs workers. Everything else in the workflow is the
same whichever you pick.

| Runner | How workers run | You can talk to a worker directly? | Coordinator is told when a worker finishes? | Needs |
|---|---|---|---|---|
| `subagent` | Background Claude Code subagents started by the coordinator | No — through the coordinator | Yes, automatically | Nothing extra |
| `herdr` | One Herdr tab per worker | Yes, in its tab | Yes, through a background wait | Herdr; coordinator started inside a Herdr workspace |
| `manual` | You open each worker session yourself and paste the prompt the coordinator prints | Yes | No — tell it, or it checks result files when you next speak to it | Nothing extra |

Notes:
- With `subagent`, workers end when the coordinator's session ends. Their worktree, commits and
  result file stay, so a new worker can pick the brief up.
- If the chosen runner is not usable in a session (for example `herdr` outside a Herdr
  workspace), the coordinator says so and offers `manual` for that session.
- Change it any time: "run workflow-setup for AGENT_RUNNER".

## Starting a project

1. Create a project branch and worktree (never work on the main branch), and open Claude Code there.
2. Run **`/project-init <slug> <epic key> [requirements doc]`**. It asks its kickoff questions in one
   batch, creates the Kit as its own git repo, writes a local `CLAUDE.local.md` that imports
   `PROJECT.md` and `STATUS.md`, converts the requirements doc to cited markdown, and
   seeds the first questions.
3. Answer the seeded questions. Answers go in through `/intake`.

## Starting the coordinator

Open a session in the project worktree and say something like "act as the coordinator" (or ask
for anything the skill lists: "where are we", "spin up an agent for PROJ-123", …). On its first
reply it will:

1. read the config and the one runner file that matches `AGENT_RUNNER`;
2. read `PROJECT.md`, `STATUS.md`, the open questions and the last ~10 decisions;
3. map any workers already in flight to their tickets;
4. give you a status of ten lines or fewer, then wait.

## The daily loop

```
        new fact ──► /intake ──► DECISIONS / QUESTIONS / STATUS ──► relay to affected workers
                                        │
 "work on PROJ-123" ──► /brief ──► worktree ──► worker ──► result file
                                                              │
                         review ◄── verify ◄──────────────────┘
                            │
                          merge into project branch ──► /deploy-qa ──► QA
                            │
                       /checkpoint  (STATUS + log; safe to /clear)
```

### What you say, and what happens

| You say | The coordinator does |
|---|---|
| "Where are we?" / "Status of PROJ-123?" | Answers from `STATUS.md` plus live worker state. Same shape as `/where-are-we` |
| "Product decided X" / pastes meeting notes / hands over a new requirements doc | Runs `/intake`: extracts items, checks each against existing decisions, shows one table, writes after one confirmation, then tells the affected workers |
| "Change how PROJ-123 behaves" (ticket in flight) | Conflict check first. A conflict is shown side by side and nothing is written until you choose |
| "Work on PROJ-123" / "spin up an agent for PROJ-123" | `/brief` → new worktree → starts a worker → watches it |
| A bug or QA return on a project ticket | Briefs it; the worker follows `/project-fix` on the project branch |
| "Add acceptance criteria / a QA checklist to PROJ-123" | Drafts browser-checkable items, shows you, posts only after approval |
| "Verify PROJ-123" | Runs the `verifier` agent (one at a time if the dev server is shared) |
| "Send it to QA" | Merges finished workers, then `/deploy-qa` |
| "Log this" / "remember this" (a project fact) | `/intake`. Never memory, never a new document |
| Weekly, or the Kit looks stale | `/reconcile` |
| "I'm done for now" | `/checkpoint`, then you can `/clear` |

### How a worker runs

1. The coordinator writes the brief. A ticket with no decision or requirements section pinning its
   behavior is not briefed: it is marked `blocked-on-Q` and the question is raised instead.
2. It creates a worktree `<KEY>-<slug>` with the Kit's `new-worker-worktree` script, which also
   runs your `WORKTREE_SETUP_CMD` in it and warns if that fails.
3. It starts the worker with the model named in the brief (`sonnet` by default; `opus` for database
   queries and migrations, scheduled jobs, auth, shared libraries or cross-repo work).
4. The worker does the brief, runs `preflight`, writes `briefs/<KEY>.result.md`, commits with the
   ticket key as prefix, and runs `/checkpoint`. It never edits the brief or the Kit's main files.
5. The coordinator reads the result file and reports to you without being asked.

At most `MAX_WORKERS` (default 4) run at once.

### Review, verify, merge

- **Review depth follows risk.** Full review for shared libraries, database work,
  auth/permissions, scheduled jobs, migrations. Copy-only or tiny UI changes get a quick diff read.
- **Verify once on the integration branch** when several workers finish together: review each
  branch, merge them all into the project branch, run one verifier
  pass over every merged brief's acceptance items. A failure goes back to the owning worker.
- **Merge** is `git merge --no-ff` into the project branch. A conflict is aborted and sent back
  to the worker to resolve on its own branch.
- **Cleanup** (worker closed, worktree removed, branch deleted) happens right after the merge, on
  one confirmation from you.
- A UI ticket reaches `qa-ready` only if its result file says `Browser-verified: yes`, or you
  explicitly accept a partial result.

## Rules the coordinator holds to

- It does not write application code. If you insist, it complies and logs that in the Kit.
- It does not push, force-push or touch the main branch. Pushing happens only in `/deploy-qa` (or
  a PR you ask for), after you confirm the plan.
- It reads the tracker freely but posts, transitions or creates nothing until you approve the exact text.
- It never records a legal, security, privacy or compliance conclusion of its own. An open item
  is a question owned by the role that rules on it; a resolved one is a pointer (`Approval-ref`)
  to that role's written ruling.
- It asks several questions in one batch, and one confirmation per batch — not per item.
- It does not close or stop sessions, tabs or workers it did not start.
- No credentials in prompts, briefs, the Kit or the tracker.

## When sources disagree

`DECISIONS` (latest row that is not superseded) > requirements doc > engineering plan > log.
If that order does not settle it, the coordinator stops and asks.

## Long sessions

After each phase — workers started, reviews done, merges done — the coordinator runs
`/checkpoint` and suggests `/clear`. A fresh coordinator session picks up from `PROJECT.md`,
`STATUS.md` and the briefs with nothing lost.

## Working without a coordinator

The same Kit works solo. In one session: `/brief` a ticket, do it yourself in the project
worktree, `/checkpoint`. `/intake`, `/where-are-we`, `/reconcile` and `/project-fix`
all work the same way. The only difference is that you, not a coordinator,
write `STATUS` and `DECISIONS` (through those commands).

## Standalone bugs: the bugfix coordinator

Bugs that belong to no Kit project don't need briefs or a Kit. Start a session inside a Herdr
workspace and load the `bugfix-coordinator` skill. It keeps no state file: every answer is rebuilt
from `herdr`, `git worktree list`, `gh pr list` and the tracker.

- **"bugfix PROJ-123"** → it makes `$WORKSPACE_ROOT/fix/PROJ-123` off `origin/$MAIN_BRANCH` (workers
  never `git checkout` in the main checkout, so several can start at once), opens a tab labelled
  with the ticket slug (`PROJ-123-fix-hours`), starts a worker, names its session with `/rename`
  (Herdr copies the session title into the tab label), and hands it `/bugfix PROJ-123`.
- The worker diagnoses, stops at **plan approval in its own tab**, then implements, verifies (on
  its own dev stack if `DEV_SLOT_*` is set) and opens its own PR. `/bugfix` can also label the
  ticket with the release that shipped the bug (`RELEASE_MERGE_PATTERN`).
- **One watcher for the whole workspace** (`watch.sh`, run with the Monitor tool) reports every
  worker that leaves `working` or gets blocked, unprompted. It replaces one `herdr agent wait` per
  worker, which can miss stops. It keeps state between re-arms, so only real changes are reported.
- **"list my PRs"**, **"status of PROJ-123"**, **"board"** → a ≤10-line table; **"clean up
  PROJ-123"** → removes the tab, worktree and merged branch after one confirmation.

No merging: each bug ends as its own PR to `$MAIN_BRANCH`.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| A command stops and runs `workflow-setup` | A config key it needs is not in your config file yet. Answer once; it continues |
| "No Kit" | The worktree has no `CLAUDE.local.md` import and no Kit under `$KITS_DIR`. Run `/project-init` |
| Verifier says the dev server serves another worktree | Your dev server is shared. Set the `DEV_SLOT_*` commands so each worktree can use its own stack, or switch it (`$DEV_SERVER_SWITCH_CMD` in the target worktree) — check first that no other worker is mid-test |
| A new worktree does not run | `WORKTREE_SETUP_CMD` is empty or failed. Fix it, or set the worktree up by hand |
| Coordinator can't start workers | Runner not available in this session. Use `manual` for now, or fix the runner |
| A ticket stays `blocked-on-Q` | Its governing question is still open. Answer it through `/intake` |
| `STATUS.md` keeps growing | It is capped at about 80 lines. `/checkpoint` moves history to `log/`; `/reconcile` enforces it |

## Adapting it

- **Standing rules.** `.claude/skills/project-kit/templates/brief.md` ends with rules copied into
  every brief. Edit them to fit your project (files never to stage, pages never to open, and so on).
- **Tracker.** Commands say "read the ticket" and use whatever tracker tools the session has. With
  `TRACKER=none`, tickets are just the keys you put in `STATUS.md`.
- **Herdr** is optional. Like any third-party tool, check whether your workplace needs to review
  it before you install it.
- **Sprint workflow.** The two fit together: `coder`, `pr-reviewer` and `qa-engineer` are reused,
  and `/deploy-qa` (merge into a long-lived QA branch) sits beside `/deploy` (rebuild a personal
  staging branch).
