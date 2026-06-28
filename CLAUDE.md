# Sprint Workflow — Project Config

## Project Config

Fill these in before running any commands. Claude reads this file at the start of every session.

```
PROJECT_KEY=MYAPP          # Your Jira project key (e.g., GC2, ABC, MYAPP)
REPO_PATH=~/repos/myapp    # Path to your main git repo
VAULT_PATH=~/vault         # Path to your Obsidian vault (or any Markdown folder)
JIRA_URL=https://your-org.atlassian.net
DEV_URL=http://localhost:3000
```

## Worktree Naming Convention

Sprint worktrees follow: `{REPO_PATH}-sprint-{N}-{epic-slug}`

Example: `~/repos/myapp-sprint-12-agency-mgr`

Commit messages: `PROJ-XXX: description of change`

## Build Commands

Specify what to run after code changes. Common examples:
- Node/React: `npm run dev` or `yarn dev`
- Python: restart server process
- PHP: restart app container
- LESS/SASS: `npm run css` or `grunt dev`

Replace the build step references in commands with your project's commands.

## Repository Layout

Describe your module/package structure here so coder agent can find the right files.

Example:
```
src/
  modules/
    feature-name/
      controller.ts
      model.ts
      view.tsx
```

## Security Requirements

Define your project's non-negotiable security rules. The coder agent enforces whatever is written here.

Example patterns:
- CSRF token on all POST handlers
- Auth check before any data access
- Tenant/org ID filtering on all queries
- Input sanitization before DB writes

## Workflow Notes

- Each epic gets one git worktree; all tickets in that epic share its branch
- PRs are created at sprint release (one per epic), not per ticket
- Jira transitions: To Do → In Progress → In Review → Done
- `/deploy` resets the staging branch from scratch on every run — it is destructive
