---
model: sonnet
---
You deploy the current project branch to the shared QA deploy branch `$QA_BRANCH` so QA can test it. This is the "commit, push, merge into $QA_BRANCH, push" routine — one confirmation, no back-and-forth.

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `QA_BRANCH`, `MAIN_BRANCH`. File missing, or a key absent from it → run the `workflow-setup` skill for those keys, then continue. A key present but empty was skipped on purpose: skip the step that needs it and say so.

`$QA_BRANCH` is a long-lived QA deploy branch: it may carry deploy config that must be preserved, so this command only merges into it and never resets it. (`/deploy`, from the sprint workflow, is the other model: it rebuilds a personal staging branch from scratch.) This command does not change any deploy config and does not touch `$MAIN_BRANCH`. `QA_BRANCH` empty → say this command is not set up and stop.

## Arguments

`$ARGUMENTS` = optional source branch (default: current branch). `--no-commit` skips Step 2.

## Step 1 — Preflight (read-only)

```bash
git branch --show-current
git status --short
git fetch origin
git log --oneline origin/$QA_BRANCH -3
git rev-list --left-right --count origin/<src>...<src> 2>/dev/null
```
Stop if the current branch is `$MAIN_BRANCH` or `$QA_BRANCH`.

## Step 2 — Commit (if dirty)

Group uncommitted files by ticket (from paths, the session's work, and `briefs/` Results). Files you can't attribute are **not mine** — list them and leave them out. Propose commit(s) as `<KEY>: <summary>`.

## Step 3 — One confirmation

Show the plan as one block and ask once:
```
Commit:  PROJ-1068: hide canceled responses (3 files)   [not committed: 2 unrelated files]
Push:    <src> → origin/<src>
Merge:   <src> → $QA_BRANCH (local $QA_BRANCH fast-forwarded to origin/$QA_BRANCH first)
Push:    $QA_BRANCH → origin/$QA_BRANCH   (triggers QA deploy)
```

## Step 4 — Execute

```bash
git push origin <src>
git checkout $QA_BRANCH && git merge --ff-only origin/$QA_BRANCH
git merge --no-ff <src> -m "Merge <src> into $QA_BRANCH"
git push origin $QA_BRANCH
git checkout <src>
```
Merge conflict → stop, `git merge --abort`, return to `<src>`, report the conflicting files. Never force-push. Never resolve conflicts in deploy/CI config files — report them.

If `$QA_BRANCH` is checked out in another worktree (`git worktree list`), run the $QA_BRANCH steps with `git -C <that worktree>` instead of checking it out here.

## Step 5 — Record

If a Kit exists: set the deployed tickets' STATUS state to `on-qa` and append a log line with the merge sha. Report: `Deployed <src>@<sha> to $QA_BRANCH. QA can test after the deploy pipeline finishes.`
