You write a self-contained work brief for one ticket, so a fresh worker agent can finish it in 1–3 turns without asking for context.

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `WORKSPACE_ROOT`, `TRACKER`. File missing, or a key absent from it → run the `workflow-setup` skill for those keys, then continue. A key present but empty was skipped on purpose: skip the step that needs it and say so.

**Tracker:** use whatever tools this session has for `$TRACKER` (Jira or Linear MCP tools, `gh issue` for GitHub). `TRACKER=none` or no tools → skip tracker steps and say so.

## Arguments

`$ARGUMENTS` = `<KEY> [extra instructions]`. Several keys separated by spaces → one brief each.

Load the `project-kit` skill. Find the Kit dir (its §1); no Kit → stop and suggest `/project-init`. All paths below are relative to the Kit dir.

## Step 1 — Gather (read-only)

- Tracker: read the ticket — summary, description, acceptance criteria, latest comments.
- Kit: STATUS row; `grep -n "<KEY>"` and the ticket's subject terms in DECISIONS and QUESTIONS; follow `Superseded by` chains to the current rule.
- Requirements: the relevant `§` in the latest `brd/BRD-v*.md` (outline via `grep -n "^#"`, then read only that section).
- Code: locate the entry points. Name files and functions; identify the likely root cause and **every layer** the behavior passes through (UI → client code → server handler → data layer) — fixes fail when they patch one layer at a time.
- Collisions: other `briefs/*.md` with an active state in STATUS whose files overlap → put those files under "Do NOT touch".

## Step 2 — Blockers

If an open QUESTIONS row blocks this ticket, or the tracker and DECISIONS disagree, or **no non-superseded D-### / requirements § pins the behavior (the template's "Governing rule" line would read NONE)**, don't write a brief that guesses. Set the STATUS row to `blocked-on-Q`, report the blocker (and offer `/intake` of the user's answer). No worker is started on a `blocked-on-Q` ticket. Otherwise continue.

## Step 3 — Write `briefs/<KEY>.md`

Use `templates/brief.md` (frozen work order incl. Standing rules) and create the empty `briefs/<KEY>.result.md` from `templates/brief-result.md`. Rules:
- Worktree: in a coordinated workspace, a dedicated worktree `$WORKSPACE_ROOT/<KEY>-<slug>` on branch `<KEY>-<slug>` with base = project branch (the coordinator creates it — coordinator skill §6). Solo session: the project worktree itself.
- Acceptance items are browser-verifiable ("Go to X, do Y, confirm Z") for UI work, or a command and its expected output for non-UI work, and list the roles that must be checked.
- Model: `opus` when the change touches database queries or migrations, scheduled jobs, auth or permission checks, shared libraries, or spans repos; `sonnet` for everything else (copy, templates, small UI fixes, tests, QA returns). Give a one-line reason.
- Cite D-### and requirements § instead of restating long text.
- ≤ ~60 lines (a longer brief means the report is leaking into it: reports go in the result file).
- Fill "Tests this may break": grep E2E and unit tests for the behavior being changed; "none known" only after grepping.
- Fill "Governing rule" with the D-###/requirements § that pins the behavior.

## Step 4 — Update STATUS

Set the row's state to `briefed`. Report the brief path and a one-line launch instruction:
`Worker prompt: "Do <kit dir>/briefs/<KEY>.md (frozen; write your report to <KEY>.result.md). Run preflight before finishing. Stop when exit criteria are met, then /checkpoint."`
Worktree: create it with `<project-kit skill dir>/scripts/new-worker-worktree <KEY> <slug>`.
