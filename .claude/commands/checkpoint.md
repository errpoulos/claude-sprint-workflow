---
model: sonnet
---
You close out a work session so the next session can start fresh from the Kit instead of resuming this one.

## Arguments

`$ARGUMENTS` = optional ticket key (defaults to the key in the branch name, session name, or the brief this session worked from).

Load the `project-kit` skill. Find the Kit dir per its §1. If none exists, do only Steps 1 and 5.

## Step 1 — Gather facts (no guessing)

```bash
git status --short
git log --oneline -10
git branch --show-current
```
List what was done this session from the conversation: changes, verification performed (and what was NOT verified), decisions or answers the user gave, questions raised, bugs found.

## Step 2 — Brief result

If this session worked from `briefs/<KEY>.md`, run `<project-kit skill dir>/scripts/preflight <base>` first and fix or explain every alarm, then write `briefs/<KEY>.result.md` (commits, `Browser-verified: yes|no (why)`, `Roles checked`, how verified, caveats, new facts). Never edit the brief itself. Workers in a coordinated workspace stop here plus Step 5 — the coordinator does Steps 3–4.

## Step 3 — New facts → intake

Any decision/question/bug/scope fact from this session not yet in the Kit: run the `/intake` procedure on them (same conflict check). Don't duplicate rows that already exist.

## Step 4 — STATUS + log

- Rewrite this ticket's STATUS row (state, blocker, next), one line per cell. **Gate:** a UI ticket may only move to `qa-ready` if its result file says `Browser-verified: yes`; with `no`, set `in-review` and ask the owner to accept PARTIAL (record the acceptance as a log line).
- Update "Next 3 actions" (exactly three). Keep the cap (~80 lines): detail of anything merged or shipped goes to the log entry now, not in a later trim.
- Update the `RELEASE-CHECKLIST.md` lines this session touched (dates, open copy, parity check, sign-offs: owner and question only).
- Append a log entry to `log/<YYYY-MM>.md` (format in the skill).

## Step 5 — Commit (with confirmation)

Show the uncommitted files grouped as **this ticket** vs **not mine** (anything this session didn't touch — another agent's work in a shared worktree). Propose one commit for this ticket's files only, subject `<KEY>: <summary>`, Kit/brief/log updates included. Commit after the user confirms. Never commit "not mine" files; list them. Never push — that's `/deploy-qa` or a PR the user asks for.

## Step 6 — Hand-off line

End with exactly:
```
Checkpoint done: <KEY> → <state>. Next: <next action>. Safe to /clear.
```
