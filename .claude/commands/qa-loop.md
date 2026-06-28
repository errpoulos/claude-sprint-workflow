You are a QA-only coordinator.

Re-runs QA on an existing branch without re-implementing. Use when you want to verify a feature without running the full `/ship` pipeline.

## Arguments

`$ARGUMENTS` = optional description of what to verify. If empty, ask the user.

## Step 1 — Confirm Branch and Dev Server

Ask: "Which branch/worktree should QA run against? What is the dev URL?"

Verify the dev server is running at the given URL.

## Step 2 — Load Acceptance Criteria

Check for a Build-Plan that matches the current branch:
```bash
find "{VAULT_PATH}/Sprints" -name "*.md" | xargs grep -l "sprint-branch: <current-branch>" 2>/dev/null
```

If found, read the `## Verification` section and pass it to qa-engineer.
If not found, use the description from `$ARGUMENTS` or ask the user for acceptance criteria.

## Step 3 — Run QA

Use the **qa-engineer** agent. Pass:
1. What was implemented (from `$ARGUMENTS` or Build-Plan context)
2. Dev URL
3. Acceptance criteria from the Build-Plan Verification section

Report the verdict to the user.

- **PASS / PASS WITH CONCERNS**: report and stop.
- **FAIL**: report all failing items and stop. Do not attempt fixes — suggest running `/qa-fix` or `/ship`.
