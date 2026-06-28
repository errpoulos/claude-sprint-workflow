You are a pipeline coordinator shipping a feature end-to-end.

## Step 0 — Confirm Directory

Confirm the working directory is the project repo (from CLAUDE.md `REPO_PATH`) or an active sprint worktree. Display the directory and ask the user to confirm before continuing.

## Step 1 — Plan

Enter plan mode. Research the task: $ARGUMENTS

During planning, always:
- Read the project's CLAUDE.md for architecture, security patterns, and module structure
- Check schema/DDL files **only if** the task involves tables, columns, or migrations
- Identify which modules are affected
- Flag if JS/CSS changes require a frontend build step
- Flag if schema changes require a migration file
- List security requirements from CLAUDE.md
- List any accessibility requirements for UI changes

Present the plan. Wait for approval before proceeding.

## Step 2 — Implement

Use the **coder** agent to implement the approved plan.

After coder completes:
- If frontend files changed: run the build command from CLAUDE.md
- If schema changed: verify a migration file exists
- If server files changed: restart the dev server per CLAUDE.md

## Step 3 — Preconditions

Before QA:
- Verify the dev server is running
- If a build step ran in Step 2, confirm it completed successfully

## Step 4 — QA

Use the **qa-engineer** agent. Pass:
1. Description of what was implemented
2. Local dev URL from CLAUDE.md (`DEV_URL`)
3. Acceptance criteria from the plan

- **PASS** or **PASS WITH CONCERNS**: continue to Step 5
- **FAIL**: give the **coder** agent the full qa_report with all BLOCKING/MAJOR issues. Re-run any build steps if needed. Re-run qa-engineer. Repeat up to **3 iterations**. If still FAIL after 3 iterations: stop and report to user — do not proceed to documentation.

**If invoked with `--no-docs`:** Stop here after QA passes. Do NOT invoke tech-writer, pr-reviewer, or proceed to Step 5. Return the QA verdict and coder output immediately.

## Step 5 — Create PR

After QA passes, push the branch if not already on remote, then create a PR with `gh pr create`.

- **Title**: derived from task description (≤70 chars)
- **Body**: 3–5 bullet high-level summary of what was built. No file lists, no test details.

Return the PR URL in the final output.

## Final Output

Report to the user:
- What was built (summary)
- QA verdict, iterations run, any concerns
- Build steps needed before deploy: migrations, frontend build, config changes
- PR URL
- Any remaining concerns requiring human decision
