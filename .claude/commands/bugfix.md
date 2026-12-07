You fix one standalone bug: a ticket that is not part of a sprint epic or a Kit project. You make a worktree off the main branch, find the root cause, fix it after the user approves the plan, verify it, and open a PR. No vault or Kit bookkeeping.

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `WORKSPACE_ROOT`, `MAIN_BRANCH`, `WORKTREE_SETUP_CMD`, `BUILD_CMD`, `TRACKER`, `RELEASE_MERGE_PATTERN`. Missing file or key → run the `workflow-setup` skill for those keys, then continue.

A bug on a ticket of an in-flight Kit project belongs to `/project-fix`, not here. Say so and stop.

## Arguments

`$ARGUMENTS` = a ticket key, e.g. `PROJ-890`. Below, `KEY` = `$ARGUMENTS` and `W` = `$WORKSPACE_ROOT/fix/KEY`.

## Step 0 — Read the ticket

Read the ticket with the session's tracker tools: summary, description (condensed), repro steps / acceptance criteria, existing labels. Can't read it (wrong key, no access, `TRACKER=none`) → ask the user to paste the bug and continue.

The only tracker write this command may make is the release label in Step 2b. Anything else (comment, transition) → show the exact text and post only after the user approves it.

## Step 0a — Suggest a session name

Derive a title `KEY-<word>` or `KEY-<word>-<word>` from the summary: at most three hyphen segments, the key counts as one. E.g. `PROJ-890-fix-hours`, not `PROJ-890-fix-hours-save`. Print on its own line:

```
Suggested session name: /rename <title>
```

Skip this step if the caller said the session is already named (the `bugfix-coordinator` does that).

## Step 1 — Worktree and branch

Skip if the caller said the worktree already exists — work there.

Do not `git checkout` in the main checkout: other sessions may be using it.

```bash
MAIN=<main checkout: first line of `git worktree list`>
git -C "$MAIN" fetch origin "$MAIN_BRANCH"
git -C "$MAIN" worktree add "$W" -b KEY "origin/$MAIN_BRANCH"   # branch exists → git worktree add "$W" KEY
cd "$W" && <run $WORKTREE_SETUP_CMD if set>
```

Branch = the bare key. Re-run with the worktree already there → say "EXISTS", reuse it, and still make sure the setup command's output (local env files, deps) is present. Every later step runs in `$W`.

## Step 2 — Diagnose (plan mode)

- Find the responsible code (Explore, or read directly). Read the project's `CLAUDE.md` for security / auth / data-scoping rules when the bug touches those.
- Name the **root cause**, not the symptom.
- Scan for **sibling occurrences** of the same root cause (the same broken query pattern, the same unparsed response, …) and plan to fix them all in one pass.
- Note whether the fix needs `$BUILD_CMD` or a server restart.

Present diagnosis + proposed fix as a plan. **Wait for approval.**

## Step 2a — Which release shipped it (only if `RELEASE_MERGE_PATTERN` is set)

`RELEASE_MERGE_PATTERN` is a regex matching the subject of release merge commits on `$MAIN_BRANCH` (e.g. `release[- ][0-9]{8}`).

1. Find the commit that introduced the broken logic: `git blame -L <a>,<b> $MAIN_BRANCH -- <file>`, or `git log --follow -p -L <a>,<b>:<file> $MAIN_BRANCH`. Pick the commit that brought in the bug, not the last one to touch the lines.
2. List release merges oldest first. `--first-parent` keeps only the real merge-into-main commits, not intermediate merges into the release branch:
   ```bash
   git log "$MAIN_BRANCH" --first-parent --format="%H %s" --reverse | grep -iE "$RELEASE_MERGE_PATTERN"
   ```
3. The first one with `git merge-base --is-ancestor <introducing> <release>` is the release. Label = `release-<merge date>` from `git show -s --format=%cd --date=format:%Y%m%d <release>`. Use the commit's merge date, never the date in the branch name (release branches often merge later than their name says).
4. No match → the bug never shipped in a release. Say so and skip 2b.

## Step 2b — Add the release label

Add the label from 2a to the ticket, **keeping** the existing labels from Step 0. Skip if 2a found none or the tracker has no labels.

## Step 3 — Implement

Use the **coder** agent for the approved plan. Every commit starts with `KEY: ` (e.g. `PROJ-890: scope hours query to the org`). Fix every sibling from Step 2. Then run `$BUILD_CMD` if built assets changed, restart the server if needed, and check a migration exists if the schema changed.

## Step 4 — Verify

Run the **verifier** agent on the ticket's repro steps, targeting `$W`. If the project has per-worktree dev stacks (`DEV_SLOT_UP_CMD` set), use this worktree's own stack — never switch the shared one. No browser available → ask the user to verify before Step 5.

## Step 5 — Open the PR

```bash
git push -u origin KEY
gh pr create --base "$MAIN_BRANCH" --title "KEY: <short bug summary>" --body "..."
```

Title ≤70 chars. Body: root cause (1–2 sentences), what changed (incl. sibling fixes), test plan, post-merge steps (migrations, config).

## Final report

```
Ticket:        KEY — <summary>
Worktree:      $W  (branch KEY)
Root cause:    <one line>
Introduced in: <release label | not from a release | not checked>
Files:         <changed files>
PR:            <url>
```

Then any post-merge steps.
