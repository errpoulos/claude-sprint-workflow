# Project context (local — not committed)
@{{kit dir}}/PROJECT.md
@{{kit dir}}/STATUS.md

## Environment (do not ask, do not change)
- Local dev only: `{{DEV_URL}}`. Sign in: {{DEV_LOGIN}}. Never paste credentials into chat,
  docs, commits, or the tracker.
- Never target staging or production for dev testing. The only QA touchpoint is the deploy
  branch `{{QA_BRANCH}}` (use `/deploy-qa`).
- Dev server: {{"each worktree runs its own" | "one shared server — check which worktree it serves (`DEV_SERVER_CHECK_CMD`) before browser testing"}}.

## Project rules
- Kit formats and read order: `project-kit` skill. New facts → `/intake`. End of session → `/checkpoint`.
- Kit dir: `{{kit dir}}` (separate repo; commit Kit edits there, by file name). Worker scripts: the `scripts/` folder of the `project-kit` skill (`new-worker-worktree`, `preflight`).
- Commit subjects start with the ticket key (`{{TRACKER_PROJECT_KEY}}-123: ...`).
