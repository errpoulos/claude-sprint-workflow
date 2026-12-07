---
name: workflow-setup
description: |
  First-run setup for the coordinator workflow (coordinator skill, project-kit skill and the Kit
  commands and agents). Creates or completes the per-developer config file
  (`~/.config/claude-sprint-workflow/config.env`) that holds every path, URL, branch name and
  tool choice the other files refer to as `$NAME`. Infers what it can, asks the user for the rest
  in one batch, and writes the file.

  Use when a command, skill or agent says "run workflow-setup", when the config file is missing
  or lacks a needed key, or when the user says "set up the workflow", "configure the
  coordinator", "change my runner / tracker / QA branch", or "switch to/from herdr".
---

# workflow-setup

Every file in the coordinator workflow writes machine- and project-specific values as `$NAME`.
They all come from one file:
`${CSW_CONFIG:-${XDG_CONFIG_HOME:-~/.config}/claude-sprint-workflow/config.env}` (`KEY=value`,
one per line). Key list and meanings: `config.example.env` next to this file.

Working on several projects? Keep one file per project and point `CSW_CONFIG` at the right one
(for example from the project's shell env or `.envrc`).

## Rules
- **No secrets.** The file holds paths, URLs, names and commands. Never ask for, accept, or write
  a password, token, key or credential. If the user offers one, decline and ask for the *path* of
  the file that holds it instead.
- **Infer first, ask once.** Never ask what you can read. Ask everything else in ONE
  AskUserQuestion batch (max 4 questions per call; group related keys; use "Other" for free text).
- **Only what is needed.** Called for specific keys → resolve only those. Called with no keys →
  walk the whole file.
- Never overwrite a non-empty value without showing old → new and getting a yes.
- Adding a third-party tool (a terminal multiplexer, an MCP connector, a browser extension) may
  need a security review where the user works. Say so once when they pick one; do not assess or
  approve it yourself.

## Steps

1. **Read** the config file if it exists. List keys that are missing (limited to the requested
   keys, if any). Nothing missing → say so and stop.

2. **Infer** (read-only commands only; do not connect to anything):
   | Key | How to infer |
   |---|---|
   | `WORKSPACE_ROOT` | parent of the main checkout: `dirname "$(git worktree list \| head -1 \| awk '{print $1}')"` |
   | `KITS_DIR` | `$WORKSPACE_ROOT/kits` (created later, on the first `/project-init`) |
   | `MAIN_BRANCH` | `git symbolic-ref --short refs/remotes/origin/HEAD` (strip `origin/`); else `main` or `master`, whichever exists |
   | `BUILD_CMD`, `LINT_CMD` | the project's `CLAUDE.md`, `package.json` scripts, `Makefile`, `composer.json`, `pyproject.toml` |
   | `WORKTREE_SETUP_CMD` | a setup script in the repo (`bin/setup`, `scripts/bootstrap`, `make setup`); else the package manager's install command |
   | `DEV_URL` | the project's `CLAUDE.md` (`DEV_URL=`), README, or dev-server config |
   | `TRACKER` | which tracker tools this session lists (Jira/Atlassian, Linear, GitHub via `gh`); `JIRA_URL` in `CLAUDE.md` |
   | `TRACKER_BASE_URL`, `TRACKER_PROJECT_KEY` | `JIRA_URL` / `PROJECT_KEY` in `CLAUDE.md`; prefix of ticket keys in `git log --oneline -30`; `gh repo view` for GitHub Issues |
   | `NOTES_DIR` | `VAULT_PATH` in `CLAUDE.md` |
   | `BROWSER_TOOL` | which browser tools this session lists (Chrome extension, Playwright MCP/CLI) |
   | `AGENT_RUNNER` | `command -v herdr` + `$HERDR_ENV` tell you whether `herdr` is *available*; still ask |
   `QA_BRANCH`, `QA_ENV_LABEL`, `DEV_LOGIN` and the dev-server check/switch commands are asked,
   not guessed. A value found in the project's own `CLAUDE.md` counts as inferred.

3. **Ask** the remaining keys in one batch. Show inferred values as the first option
   "(detected)". Always offer "skip — I don't use this" for the optional keys (`NEW_WORKTREE_CMD`,
   `WORKTREE_SETUP_CMD`, `BUILD_CMD`, `LINT_CMD`, `DEV_LOGIN`, `DEV_SERVER_CHECK_CMD`,
   `DEV_SERVER_SWITCH_CMD`, `DEV_SLOT_*`, `QA_BRANCH`, `QA_ENV_LABEL`, `RELEASE_MERGE_PATTERN`,
   `NOTES_DIR`); a skipped key is written
   as empty and the steps that need it are skipped, with a line saying so.

   **`AGENT_RUNNER`** (how the coordinator runs worker agents) — always a question, with these options:
   - `subagent` — workers are Claude Code background subagents started by the coordinator. No extra tool. (Recommended default)
   - `herdr` — workers run in their own Herdr tabs; needs Herdr installed and the coordinator started inside a Herdr workspace.
   - `manual` — the coordinator writes the brief and prints a prompt; you start each worker session yourself.

   **Shared dev server** — ask once: "Does each worktree run its own dev server, or does one
   server serve one worktree at a time?" Own server → leave `DEV_SERVER_CHECK_CMD` and
   `DEV_SERVER_SWITCH_CMD` empty. Shared → ask for both commands, then ask whether a worktree can
   also start its own stack ("slot") for parallel testing; yes → ask for the three `DEV_SLOT_*` commands.

4. **Write** the file (create the folder; mode 600). Keep keys in `config.example.env` order, keep
   its comments, quote values that contain spaces. Show the final file content back.

5. **Report** in ≤8 lines: file path, keys set, keys left empty and what that turns off, and
   "change later by asking for `workflow-setup <KEY>`".

## How other files use it
- Commands and skills: read the config before the first step; if the file or a key they need is
  missing, run this skill for those keys, then carry on with the original request.
- Agents (subagents cannot ask the user): if a needed key is missing, stop and return
  `config missing: <KEY> — caller runs workflow-setup`.
- Scripts in `project-kit/scripts/` source the same file.
