You are a QA-return and demo-issue fix coordinator.

Handles two sources of issues: Jira QA feedback on a specific ticket, and issues recorded in the sprint's Demo.md. Both are fixed in the worktree. Demo issues get new Jira tickets created before fixing.

## Config (from CLAUDE.md)
- `PROJECT_KEY`, `REPO_PATH`, `VAULT_PATH`, `JIRA_URL`

## Arguments

`$ARGUMENTS` = a Jira ticket ID (e.g. `MYAPP-456`), or empty to process Demo.md issues only

## Step 0 — Load Jira Tools

`select:mcp__claude_ai_Atlassian__getJiraIssue,mcp__claude_ai_Atlassian__getTransitionsForJiraIssue,mcp__claude_ai_Atlassian__transitionJiraIssue,mcp__claude_ai_Atlassian__addCommentToJiraIssue,mcp__claude_ai_Atlassian__fetch,mcp__claude_ai_Atlassian__createJiraIssue,mcp__claude_ai_Atlassian__atlassianUserInfo`

Get current user account ID: `atlassianUserInfo()` — needed for ticket assignment.

## Step 1 — Read Demo.md for Untracked Issues

Find the most recent sprint's Demo.md:
```bash
find "{VAULT_PATH}/Sprints" -path "*/Meetings/Demo.md" | sort -r | head -1
```

Read the `## Demo Issues` table. Collect every row where the **Jira** column is empty.

**If `$ARGUMENTS` is a ticket ID:** filter to demo issues matching the ticket's parent epic.
**If `$ARGUMENTS` is empty:** collect all untracked demo issues across all epics.

If no untracked issues found, skip to Step 2.

**For each untracked demo issue, create a Jira ticket:**

```
createJiraIssue(
  project: {PROJECT_KEY},
  issuetype: Bug,
  summary: <issue description>,
  assignee: <current user account ID>,
  priority: <BLOCKING→Highest, MAJOR→High, MINOR→Medium>,
  parent/epic: <epic ID from the Epic column, if present>
)
```

After creating each ticket, update Demo.md — fill the **Jira** column with:
`[{PROJECT_KEY}-XXX]({JIRA_URL}/browse/{PROJECT_KEY}-XXX)`

Display a summary and ask: "Proceed to fix these along with QA issues? (Enter = yes)"

## Step 2 — Identify Worktree

**If `$ARGUMENTS` is a ticket ID:** read the Build-Plan, extract `worktree:` from frontmatter.

**If `$ARGUMENTS` is empty:** determine epics from demo issues, find matching worktrees via `git worktree list`.

Display and confirm the worktree(s) before continuing.

## Step 3 — Fetch QA Ticket Feedback (if ticket ID provided)

Fetch: `getJiraIssue($ARGUMENTS)`

Fetch recent comments:
```
GET /rest/api/3/issue/$ARGUMENTS/comment?orderBy=-created&maxResults=10
```

Display ticket summary + comments. Ask: "Are these the QA issues? Any additional context?"

## Step 4 — Load Build-Plan (if ticket ID provided)

```bash
find "{VAULT_PATH}/Sprints" -name "$ARGUMENTS-*.md"
```

Read if found. If not found, warn and proceed without it.

## Step 5 — Compile Full Issue List

Merge all sources into one prioritized list:

```
Issues to fix:
1. [BLOCKING] <QA issue> — {PROJECT_KEY}-XXX (existing ticket)
2. [MAJOR]    <demo issue> — {PROJECT_KEY}-YYY (newly created)
3. [MINOR]    <demo issue> — {PROJECT_KEY}-ZZZ (newly created)
```

Show to user. Ask: "Correct? Add/remove anything?"

## Step 6 — Transition Jira Tickets → In Progress

Transition `$ARGUMENTS` (if provided) and each newly created demo ticket to "In Progress".

## Step 7 — Fix Issues

Invoke the **coder** agent. Pass:
- Worktree path
- The full issue list from Step 5 with each issue's Jira ticket ID
- Relevant Build-Plan context (if available)
- **Commit message format:** each commit must begin with the relevant ticket key
- Fix all BLOCKING and MAJOR issues. Fix MINOR issues only if low-risk.

After coder completes, run any required build steps (frontend build, server restart per CLAUDE.md).

## Step 8 — Re-run QA

Use the **qa-engineer** agent. Pass:
1. The full issue list — verify each is resolved
2. Build-Plan Verification section — confirm no regressions
3. Dev URL from CLAUDE.md

**PASS or PASS WITH CONCERNS:** continue.
**FAIL:** pass back to coder. Repeat up to **2 more iterations**. After 2 failures: stop and report — do not update Jira or vault.

## Step 9 — Update Build-Plan

If a Build-Plan was loaded, append a `## QA Return` section:

```markdown
## QA Return — <today YYYY-MM-DD>

### Issues Reported
1. [BLOCKING] <issue> — {PROJECT_KEY}-XXX
2. [MAJOR] <demo issue> — {PROJECT_KEY}-YYY (from demo)

### Fixes Applied
- `{PROJECT_KEY}-XXX: <commit message>`
- `{PROJECT_KEY}-YYY: <commit message>`

### QA Result
<verdict> — <N iterations>
```

Review `## Deployment Checklist` — add any new deps introduced by the fix.

## Step 10 — Transition Jira → In Review

For `$ARGUMENTS` ticket (if provided): transition to "In Review", add comment:
`QA issues resolved. Re-verified on branch {project}-sprint-<N>.`

For each demo ticket: transition to "In Review", add comment:
`Fixed on branch {project}-sprint-<N>. Originated from sprint demo.`

## Step 11 — Update Sprint-Overview + Vault

In `Sprint-Overview.md`:
- Update `$ARGUMENTS` row: **Status** → "In Review", **Notes** → "QA-returned, fixed <today>"
- Add newly created demo tickets to the correct epic section with **Status** → "In Review"

Invoke `/todos` to regenerate `Todos.md`.

## Step 12 — Final Report

```
QA Ticket:    $ARGUMENTS — <summary> (if provided)
Demo Issues:  N new tickets created and fixed
              {PROJECT_KEY}-XXX — <issue>

Issues fixed: N total (B blocking, M major, m minor)
QA:           <verdict> | <N iterations>
Branch:       <sprint branch>
```
