You are a sprint release coordinator.

Each epic has its own branch and gets its own PR. This command can release one epic or all epics in the sprint.

## Config (from CLAUDE.md)
- `PROJECT_KEY`, `REPO_PATH`, `VAULT_PATH`, `JIRA_URL`

## Arguments

`$ARGUMENTS` is optional:
- Empty → release ALL epics in the sprint (one PR per epic, sequentially)
- A Jira epic ID (e.g. `MYAPP-100`) → release only that epic's branch
- `Sprint N` (e.g. `Sprint 12`) → target a specific sprint folder

## Step 0 — Confirm Scope

Detect all active sprint worktrees:
```bash
git -C {REPO_PATH} worktree list | grep {project}-sprint
```

Find the most recent sprint folder:
```bash
ls "{VAULT_PATH}/Sprints/" | grep -E "^Sprint [0-9]+$" | sort -t' ' -k2 -n | tail -1
```

**If `$ARGUMENTS` is an epic ID:** find its branch, confirm:
> "Release epic **MYAPP-XXX** from branch **{project}-sprint-12-<slug>**? (Enter = yes)"

**If `$ARGUMENTS` is empty:** display all epic branches, confirm:
> "Release all N epics from Sprint <N>? (Enter = yes, or type an epic ID to release just one)"

Build the release list: an ordered list of `(epic-id, epic-name, branch, worktree-path, [tickets])`.

## Step 1 — Load Jira Tools

`select:mcp__claude_ai_Atlassian__getJiraIssue,mcp__claude_ai_Atlassian__getTransitionsForJiraIssue,mcp__claude_ai_Atlassian__transitionJiraIssue,mcp__claude_ai_Atlassian__addCommentToJiraIssue`

## Step 2 — Audit Build-Plans (per epic)

For each epic, read its Build-Plans (match `epic: {PROJECT_KEY}-XXX` in frontmatter). Collect:
- `ticket`, `feature`, `status`
- `## Deployment Checklist` section
- `## File Modifications` for change summary

Flag any Build-Plan where `status` != `done`:
> "Warning: {PROJECT_KEY}-XXX (summary) not marked done. Include anyway? (y/n)"

## Step 3 — Compile Release Notes (per epic)

Write `Sprints/<sprint-folder>/Release-Notes-<epic-slug>.md`:

```markdown
# <Epic Name> — Release Notes

Epic: [{PROJECT_KEY}-XXX]({JIRA_URL}/browse/{PROJECT_KEY}-XXX)
Sprint: Sprint <N>

## Summary
<2–4 sentence overview of what this epic delivers>

## Changes

### {PROJECT_KEY}-XXX — <ticket summary>
<condensed description from Build-Plan Context + File Modifications>

## Deployment Checklist
<All deployment checklist items from this epic's tickets, aggregated>
```

Show release notes. Ask once: "All look good? (Enter = yes, or describe changes)"

## Step 4 — Check Branches are Pushed

For each epic branch:
```bash
git -C <worktree-path> log origin/<branch>..HEAD --oneline 2>/dev/null || echo "not pushed"
```

Push any with unpushed commits:
```bash
git -C <worktree-path> push origin <branch>
```

## Step 5 — Create PRs (one per epic)

For each epic:

```bash
gh pr create \
  --base main \
  --head {project}-sprint-<N>-<epic-slug> \
  --title "<Epic Name> — Sprint <N>" \
  --body "$(cat <<'EOF'
## <Epic Name>

<2–4 sentence summary>

## Tickets
- {PROJECT_KEY}-XXX: <summary>
- {PROJECT_KEY}-YYY: <summary>

## Deployment Checklist
<Epic's aggregated deployment checklist>
EOF
)"
```

Capture each PR URL. If releasing multiple epics, create all PRs before Step 6.

## Step 6 — Post PR Links to Jira

For each ticket across all released epics:
1. `addCommentToJiraIssue({PROJECT_KEY}-XXX)` → `Sprint PR: <PR URL for this ticket's epic>`
2. Find "Done", "Released", "Closed", or "Merged" transition
3. `transitionJiraIssue({PROJECT_KEY}-XXX, <transitionId>)`

## Step 7 — Update Sprint-Overview

For each released epic:
- Update ticket rows: **Status** → "Released", **Notes** → `[PR](<PR URL>)`
- In `## Builds`, add `- **PR ({project}-sprint-<N>-<slug>):** <PR URL> — Released <today>`

If all epics released, set frontmatter `status: released`.

## Step 8 — Final Report

```
Sprint:  Sprint <N>

Epics released:
  {PROJECT_KEY}-100 — <Epic One>
    Branch: {project}-sprint-<N>-<slug>
    PR:     <URL>
    Tickets: {PROJECT_KEY}-104 → Done, {PROJECT_KEY}-105 → Done

  {PROJECT_KEY}-200 — <Epic Two>
    Branch: {project}-sprint-<N>-<slug>
    PR:     <URL>
    Tickets: {PROJECT_KEY}-210 → Done

RELEASE DAY CHECKLIST:
<reprint full aggregated checklist from Todos.md>
```
