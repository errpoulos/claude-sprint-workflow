You fix a bug that belongs to an in-flight project — on the project branch (or a worktree branched from it), not off the main branch. Use this for QA returns, demo issues, and bugs filed against project tickets. (`/qa-fix` is the sprint-workflow equivalent for epic worktrees without a Kit.)

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `MAIN_BRANCH`, `TRACKER`. File missing, or a key absent from it → run the `workflow-setup` skill for those keys, then continue. A key present but empty was skipped on purpose: skip the step that needs it and say so.

**Tracker:** use whatever tools this session has for `$TRACKER` (Jira or Linear MCP tools, `gh issue` for GitHub). `TRACKER=none` or no tools → skip tracker steps and say so.

## Arguments

`$ARGUMENTS` = `<KEY> [notes]`.

Load the `project-kit` skill; find the Kit dir.

## Step 1 — Context

- Read the ticket and its linked tickets (the original dev ticket).
- Kit: `grep -n "<KEY>\|<linked key>"` in DECISIONS/QUESTIONS/STATUS; existing `briefs/` for the linked ticket.
- If the expected behavior isn't pinned by a non-superseded D-### or requirements §, and the report implies a behavior choice, ask the user once (a single AskUserQuestion), then record the answer via `/intake` **before** coding. (This is how flip-flops get prevented.)

## Step 2 — Where to work

- Solo: the current project worktree. Confirm the branch is the project branch (not `$MAIN_BRANCH`).
- Coordinated (a coordinator session is running): the coordinator should have written a brief and worktree — follow the brief.

## Step 3 — Diagnose (plan mode for anything non-trivial)

Trace the behavior through every layer (UI → client code → server handler → data layer). Scan for sibling occurrences of the same root cause and fix them in one pass. State the root cause in one sentence before editing.

## Step 4 — Fix + verify

Implement. Then verify with the `verifier` agent against the bug's repro and the linked ticket's acceptance items. Not verifiable in the browser → say exactly what was and wasn't verified.

## Step 5 — Close out

Run `preflight`, then `/checkpoint <KEY>` (STATUS → `qa-ready` only with `Browser-verified: yes` in the result file; commit `<KEY>: ...`). Offer `/deploy-qa` if `QA_BRANCH` is set. Draft the tracker comment / transition text for approval — post nothing without explicit approval.
