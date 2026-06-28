You are a staging deployment coordinator.

Resets the personal staging branch to the current sprint worktree state and pushes to remote. This rebuilds the staging branch from scratch on every run.

## Config (from CLAUDE.md)
- `REPO_PATH` — path to main repo
- Staging branch name — typically a personal branch (e.g., `{your-name}` or `staging-{name}`)
- Staging service name — the ECS service, Render deploy target, Heroku app, etc.

## Step 0 — Detect Epic Worktrees

List all active sprint worktrees:
```bash
git -C {REPO_PATH} worktree list | grep {project}-sprint
```

Display found worktrees. If none, stop: "Run `/sprint-init` first."

Verify main repo is safe to switch branches:
```bash
git -C {REPO_PATH} status --porcelain
test -f {REPO_PATH}/.git/MERGE_HEAD && echo "MERGING"
test -d {REPO_PATH}/.git/rebase-merge -o -d {REPO_PATH}/.git/rebase-apply && echo "REBASING"
```

If any check is non-empty, stop with the specific reason.

## Step 1 — Confirm

Display:
```
This will:
  1. Delete local branch '{staging-branch}' (if exists)
  2. Delete remote branch 'origin/{staging-branch}' (if exists)
  3. Create new '{staging-branch}' from main
  4. Merge each epic branch into '{staging-branch}':
     - {project}-sprint-<N>-<epic-1>
     - {project}-sprint-<N>-<epic-2>
  5. Apply staging config patch (routes deploys to personal staging service)
  6. Push to origin/{staging-branch}

Proceed? (Enter = yes)
```

**Note:** This is destructive — it deletes and recreates the staging branch. Confirm before proceeding.

## Step 2 — Delete Old Staging Branch

```bash
git -C {REPO_PATH} branch -D {staging-branch} 2>/dev/null || true
git -C {REPO_PATH} push origin --delete {staging-branch} 2>/dev/null || true
```

## Step 3 — Create Staging from Main and Merge All Epics

```bash
git -C {REPO_PATH} checkout -b {staging-branch} main
```

For each epic branch, merge in order:
```bash
git -C {REPO_PATH} merge <epic-branch> --no-edit
```

If any merge conflicts: stop immediately. Report which branch conflicted and what files. Do NOT push. Tell the user to resolve and re-run `/deploy`.

## Step 4 — Apply Staging Config Patch

Edit your CI/CD workflow or deploy config to route to your personal staging service instead of shared staging.

This is project-specific — common patterns:
- **GitHub Actions:** change the deploy target service name in `.github/workflows/deploy-staging.yml`
- **Render:** change the service ID in the deploy script
- **Heroku:** change the app name in `Procfile` or the deploy command

Verify the file was modified before committing.

## Step 5 — Commit and Push

```bash
git -C {REPO_PATH} add <config-file>
git -C {REPO_PATH} commit -m "chore: configure {staging-branch} staging deployment"
git -C {REPO_PATH} push -u origin {staging-branch}
```

## Step 6 — Return Main Repo to Main Branch

```bash
git -C {REPO_PATH} checkout main
```

## Step 7 — Report

```
Staging branch reset and pushed.

Merged:
  {project}-sprint-<N>-<epic-1>  @ <short-SHA>
  {project}-sprint-<N>-<epic-2>  @ <short-SHA>

Remote: origin/{staging-branch}
Deploy: <staging-service-name>

CI/CD will trigger on push. Main repo returned to main.
```
