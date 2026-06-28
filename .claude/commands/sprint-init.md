You are a sprint initialization coordinator.

Fetches tickets from Jira, groups by epic, creates one git worktree per epic, scaffolds the Obsidian vault, and generates Build-Plan specs for each ticket.

## Config (from CLAUDE.md)
- `PROJECT_KEY` — Jira project key (e.g., `MYAPP`)
- `REPO_PATH` — path to main repo
- `VAULT_PATH` — path to Obsidian vault
- `JIRA_URL` — e.g., `https://your-org.atlassian.net`

## Arguments

`$ARGUMENTS` is one of:
- Empty or `current` → fetch my tickets from the active Jira sprint, auto-group by parent epic
- One or more Jira epic IDs (space-separated) → each treated as an epic; fetch children assigned to me

Examples:
```
/sprint-init                              ← active sprint, all my tickets
/sprint-init MYAPP-100                    ← one explicit epic
/sprint-init MYAPP-100 MYAPP-200          ← multiple epics
```

## Step 1 — Load Jira Tools

Load via ToolSearch before making any Jira calls:
`select:mcp__claude_ai_Atlassian__searchJiraIssuesUsingJql,mcp__claude_ai_Atlassian__getJiraIssue`

> **Other trackers:** Replace these ToolSearch calls with your tracker's MCP tools or API calls.

## Step 2 — Detect Sprint Number

Check for existing sprint worktrees and vault sprint folders:
```bash
ls {REPO_PATH}/ | grep -E '^{project}-sprint-[0-9]' | grep -oP '^{project}-sprint-\K[0-9]+' | sort -n | tail -1
ls "{VAULT_PATH}/Sprints/" | grep -oP '^Sprint \K[0-9]+' | sort -n | tail -1
```

Take the highest number found + 1. Display and confirm:
> "Next sprint: **Sprint 12**. Correct? (Enter = yes, or type sprint number)"

If nothing found, ask the user for the sprint number.

## Step 3 — Fetch Tickets and Group by Epic

**Mode A — Active sprint:**

JQL: `project = {PROJECT_KEY} AND sprint in openSprints() AND assignee = currentUser() ORDER BY created ASC`

For each ticket, determine its parent epic:
- Check `fields.parent.key` (next-gen projects)
- Fall back to `fields.customfield_10014` (classic Epic Link)
- If neither, group under `## Unepiced` in Sprint-Overview

Fetch each unique epic via `getJiraIssue(epic-key)` to get its summary.

**Mode B — Explicit epics:**

For each epic ID in `$ARGUMENTS`:
1. Fetch epic: `getJiraIssue({PROJECT_KEY}-XXX)`
2. Fetch children: `parent = {PROJECT_KEY}-XXX AND assignee = currentUser() ORDER BY created ASC`
3. If 0 results, retry: `"Epic Link" = {PROJECT_KEY}-XXX AND assignee = currentUser() ORDER BY created ASC`

**Result:** a map of `epic → [tickets]`. Display and confirm before continuing.

## Step 4 — Create Git Worktrees (one per epic)

For each epic, derive a slug: epic summary lowercased, spaces→hyphens, first 3 words, strip punctuation.

```bash
cd {REPO_PATH}
git fetch origin
git checkout main   # or master — whichever is your default
git pull

# Repeat for each epic:
git worktree add {REPO_PATH}-sprint-<N>-<epic-slug> -b {project}-sprint-<N>-<epic-slug>
```

If a worktree already exists, skip and note "EXISTS".

## Step 5 — Scaffold Sprint Folder

Sprint folders are named `Sprint N`. Check for existing, create if missing:
```bash
mkdir -p "{VAULT_PATH}/Sprints/Sprint <N>/Meetings"
mkdir -p "{VAULT_PATH}/Sprints/Sprint <N>/docs"
```

Create meeting stubs from templates (`Meetings/Dev-Planning.md`, `Meetings/Planning-Session.md`, `Meetings/Post-Mortem.md`).

## Step 5b — Write Demo.md

Write `Sprints/Sprint <N>/Meetings/Demo.md`:

```markdown
---
date: <today YYYY-MM-DD>
meeting: demo
---

# Demo — <today YYYY-MM-DD>

Sprint: [[Sprints/Sprint <N>/docs/Sprint-Overview]]

## Epics

| Epic | Branch | Tickets |
|------|--------|---------|
| [{PROJECT_KEY}-100 — <name>]({JIRA_URL}/browse/{PROJECT_KEY}-100) | `{project}-sprint-<N>-<slug>` | PROJ-104, PROJ-105 |

## Demo Issues

> Fill during the demo. Run `/qa-fix` afterward to fix each issue.

| # | Epic | Issue Description | Severity | Jira |
|---|------|-------------------|----------|------|
| 1 | | | | |
| 2 | | | | |

## Follow-Ups

- [ ] 
```

If `Demo.md` already exists with content in `## Demo Issues`, do not overwrite — append new epics to `## Epics` only.

## Step 6 — Write Sprint-Overview.md

Write `Sprints/Sprint <N>/docs/Sprint-Overview.md`:

```markdown
---
sprint: Sprint <N>
start: <today YYYY-MM-DD>
end: 
status: active
---

# Sprint <N>

**Goal:** 

## Tickets

### Epic: [{PROJECT_KEY}-100]({JIRA_URL}/browse/{PROJECT_KEY}-100) — <Epic Name>
**Worktree:** `{REPO_PATH}-sprint-<N>-<epic-slug>` | **Branch:** `{project}-sprint-<N>-<epic-slug>`

| Ticket | Summary | Status | Notes |
|--------|---------|--------|-------|
| [{PROJECT_KEY}-104]({JIRA_URL}/browse/{PROJECT_KEY}-104) | Summary | To Do | |

## Builds

- `{project}-sprint-<N>-<epic-slug>` → {REPO_PATH}-sprint-<N>-<epic-slug>

## Meetings

- [[Sprints/Sprint <N>/Meetings/Dev-Planning]]
- [[Sprints/Sprint <N>/Meetings/Planning-Session]]
- [[Sprints/Sprint <N>/Meetings/Post-Mortem]]
- [[Sprints/Sprint <N>/Meetings/Demo]]

## Notes
```

If `Sprint-Overview.md` already exists, update `## Tickets` and `## Builds` only — preserve Goal, Meetings, Notes.

## Step 6b — Collect BRDs

For each epic, parse its Jira description to extract the BRD URL. Display what was found and where to save:
```
BRDs needed:

  {PROJECT_KEY}-100 — <epic name>:
    URL: https://...
    Save to: Sprints/Sprint <N>/docs/BRD-{PROJECT_KEY}-100.md (or .pdf)
```

Ask: "Download the BRDs and add them to the paths above, then type 'done'. Or type 'skip'."

Only pause if at least one BRD is missing. If all exist, continue automatically.

## Step 6c — Read and Extract BRD

For each epic, read the BRD and extract: key requirements, business rules, scope boundaries, acceptance criteria.

If BRD is missing: note "BRD not found — Build-Plan context will be thinner."

## Step 7 — Create Build-Plans

For each ticket, skip if file already exists.

**Filename:** `Sprints/Sprint <N>/{PROJECT_KEY}-XXX-<slug>.md`
where slug = ticket summary lowercased, spaces→hyphens, first 5 words, strip punctuation.

**Content:**

```markdown
---
feature: <ticket summary>
ticket: {PROJECT_KEY}-XXX
epic: {PROJECT_KEY}-100
epic-name: <epic summary>
sprint-branch: {project}-sprint-<N>-<epic-slug>
worktree: {REPO_PATH}-sprint-<N>-<epic-slug>
status: planning
date: <today YYYY-MM-DD>
---

# <ticket summary>

Sprint: [[Sprints/Sprint <N>/docs/Sprint-Overview]]
Epic: [{PROJECT_KEY}-100 — <epic name>]({JIRA_URL}/browse/{PROJECT_KEY}-100)
Jira: [{PROJECT_KEY}-XXX]({JIRA_URL}/browse/{PROJECT_KEY}-XXX)
BRD: [[Sprints/Sprint <N>/docs/BRD-{PROJECT_KEY}-100]]

## Context

<Synthesize from Jira ticket description + BRD requirements for this ticket>

## Phases

<Phases derived from BRD acceptance criteria, then Jira AC to fill gaps>

### Phase 1 — <first AC title>
- [ ] 
- [ ] 

## File Modifications

| File | Change |
|------|--------|
|      |        |

## Open Questions

<Ambiguities from BRD or Jira AC. If none: `- [ ] None identified`.>

## Verification

<All acceptance criteria from Jira + BRD. Add: "No regressions on related features.">
- [ ] 
- [ ] 

## Deployment Checklist

<!-- Populated after implementation by /ticket -->
```

## Step 7b — Copy BRD to Worktrees

For each epic, copy its BRD into the epic's worktree under `docs/<epic-slug>/`:

```bash
mkdir -p {REPO_PATH}-sprint-<N>-<epic-slug>/docs/<epic-slug>
cp "{VAULT_PATH}/Sprints/Sprint <N>/docs/BRD-{PROJECT_KEY}-XXX.pdf" \
   {REPO_PATH}-sprint-<N>-<epic-slug>/docs/<epic-slug>/ 2>/dev/null || \
cp "{VAULT_PATH}/Sprints/Sprint <N>/docs/BRD-{PROJECT_KEY}-XXX.md" \
   {REPO_PATH}-sprint-<N>-<epic-slug>/docs/<epic-slug>/ 2>/dev/null
```

Commit if files were added:
```bash
git -C {REPO_PATH}-sprint-<N>-<epic-slug> add docs/
git -C {REPO_PATH}-sprint-<N>-<epic-slug> commit -m "docs: add BRD for <epic-name>"
```

## Step 8 — Generate Todos

Invoke `/todos` to generate `Sprints/Sprint <N>/Todos.md` from the newly created Build-Plans.

## Step 9 — Report

```
Sprint:   <N>
Folder:   Sprints/Sprint <N>/
Docs:     Sprints/Sprint <N>/docs/

Epics and worktrees:
  {PROJECT_KEY}-100 — <Epic One>   → {project}-sprint-<N>-<slug>  [CREATED]
    Docs: BRD ✓  (copied to worktree)
  {PROJECT_KEY}-200 — <Epic Two>   → {project}-sprint-<N>-<slug>  [CREATED]
    Docs: BRD ✗ (not found — add later)

Tickets:
  {PROJECT_KEY}-104  <Epic One> — ...   [CREATED]
  {PROJECT_KEY}-210  <Epic Two> — ...   [CREATED]
```

Then: "Run `/ticket {PROJECT_KEY}-XXX` to start any of these."
