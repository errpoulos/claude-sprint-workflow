# Claude Sprint Workflow

A production-grade AI-assisted sprint management system built on [Claude Code](https://claude.ai/code). Manages the full development lifecycle — from sprint kickoff through ticket implementation, QA, and release — using multi-agent orchestration, Jira bidirectional integration, and a structured Obsidian vault as persistent state.

---

## What it does

At the start of a sprint, `/sprint-init` fetches your Jira tickets, groups them by epic, creates one git worktree per epic, and generates a **Build-Plan** spec file for each ticket — pre-populated with context from Jira and your BRD. From that point, running `/ticket PROJ-456` implements, QA-tests, and updates Jira for that ticket with no manual steps. `/sprint-release` creates one PR per epic and closes out Jira.

```
/sprint-init                  → worktrees + Build-Plans + vault scaffold
/ticket PROJ-456              → implement → QA → Jira update → vault update
/qa-fix PROJ-456              → fix QA-returned ticket, re-verify, re-transition
/epic PROJ-100                → run all tickets in an epic sequentially
/sprint-release               → release notes + PRs + Jira transitions
/deploy                       → reset staging branch, merge all epics, push
```

---

## Design

### Why multi-agent?

The pipeline separates concerns across specialized agents with hard role boundaries. The **coder** agent writes code and never browses the web or runs tests. The **qa-engineer** agent browses the running app and verifies behavior but never edits files. The **tech-writer** writes docs but never touches source. This prevents the common failure mode where a single agent fixes the code, "tests" by re-reading it, and declares success.

```
                    ┌─────────────────────────────────────────────────────────┐
  /ticket PROJ-456  │                    /ship pipeline                        │
  ─────────────────►│                                                          │
                    │  Plan Mode ──► coder agent ──► qa-engineer agent         │
                    │                    ▲                  │                  │
                    │                    │      FAIL (≤3x)  │                  │
                    │                    └──────────────────┘                  │
                    │                                        │ PASS             │
                    │                             tech-writer agent             │
                    │                             pr-reviewer agent             │
                    └─────────────────────────────────────────────────────────┘
                    │
                    ▼
  Jira transition → "In Review"
  Vault: Build-Plan status → done
  Sprint-Overview row → Done
  Todos.md regenerated
```

### Why Build-Plans?

Each ticket gets a Markdown spec (`PROJ-456-slug.md`) that lives in the Obsidian vault. It's generated at sprint init from Jira + BRD content, then reviewed and approved before implementation starts. When `/ship` enters plan mode, the phases are **pre-drafted** — the human reviews rather than authors from scratch. This compresses the plan-approval step from minutes to seconds and makes the implementation intent explicit and auditable.

```yaml
---
feature: Add validation to agency form
ticket: PROJ-456
epic: PROJ-100
worktree: ~/repos/myapp-sprint-12-agency-mgr
status: planning
---
## Context
## Phases
## File Modifications     ← filled by coder agent
## Open Questions
## Verification           ← passed to qa-engineer
## Deployment Checklist   ← filled after implementation
```

### Why git worktrees?

Each epic gets its own worktree (`myapp-sprint-12-<epic-slug>`). All tickets in that epic commit to the same branch. This allows parallel development across epics without branch-switching or stash management, and makes it natural for `/sprint-release` to create one PR per epic with a coherent diff.

### Why Obsidian as state?

Sprint state (ticket status, deployment checklists, QA results) needs to persist across multiple Claude sessions and be human-readable without tooling. Markdown files in a vault satisfy both. The `/todos` command compiles a live checklist from Build-Plan files in under a second — no LLM needed, no API calls, just a Python script scanning frontmatter.

### The QA loop has a hard stop

The QA iteration limit is 3. If QA fails after 3 coder passes, the workflow stops and reports to the human rather than spiraling. This is deliberate — it prevents both token burn and the "hallucinated fix" failure mode where the agent convinces itself the issue is resolved without it actually being fixed.

### Jira as a first-class integration

The Atlassian MCP server enables real bidirectional Jira integration: fetching ticket details and acceptance criteria, transitioning statuses (To Do → In Progress → In Review → Done), adding comments with branch/PR links, and creating tickets from demo issues. The workflow treats Jira as the source of truth for tickets and the vault as the source of truth for implementation state — they stay in sync.

---

## Vault structure

```
vault/
├── Sprints/
│   └── Sprint 12/
│       ├── docs/
│       │   ├── Sprint-Overview.md      ← ticket table + worktree info (auto-populated)
│       │   ├── BRD-PROJ-100.md         ← add before /sprint-init continues
│       │   └── BRD-PROJ-200.md
│       ├── PROJ-456-agency-form.md     ← Build-Plan per ticket
│       ├── Todos.md                    ← auto-generated checklist
│       ├── Release-Notes-agency-mgr.md ← auto-generated at release
│       └── Meetings/
│           ├── Dev-Planning.md
│           ├── Planning-Session.md
│           ├── Post-Mortem.md
│           └── Demo.md                 ← epic table + demo issues
├── Templates/
├── Projects/
└── Docs/
```

---

## Setup

### Prerequisites

- [Claude Code](https://claude.ai/code) installed
- [Atlassian MCP](https://modelcontextprotocol.io/) connected in Claude Code settings
- [Obsidian](https://obsidian.md/) (or any Markdown editor — vault is plain files)
- `gh` CLI authenticated
- Git worktrees supported (standard git)

### Configure for your project

1. Copy `.claude/` into your home directory (merges with existing `~/.claude/`)
2. Copy `vault/` to your Obsidian vault location
3. Edit `CLAUDE.md` — fill in the four config vars:

```markdown
## Project Config
PROJECT_KEY=MYAPP
REPO_PATH=~/repos/myapp
VAULT_PATH=~/Documents/vault
JIRA_URL=https://your-org.atlassian.net
```

4. Adapt the **coder agent** (`~/.claude/agents/coder.md`) for your tech stack — security rules, build commands, and file structure are stack-specific
5. Run `/sprint-init` at the start of your next sprint

### Adapting to other issue trackers

The commands use Jira via the Atlassian MCP server. To use Linear or GitHub Issues:
- Replace `mcp__claude_ai_Atlassian__*` tool calls with your tracker's MCP or API
- The transition steps (`getTransitionsForJiraIssue`, `transitionJiraIssue`) map to Linear's status update or GitHub's label/state API
- Build-Plan generation in `/sprint-init` works the same — just pull ticket data from your tracker instead

---

## Command reference

| Command | What it does |
|---------|-------------|
| `/sprint-init [EPIC-IDs...]` | Fetch tickets, create worktrees, generate Build-Plans, scaffold vault |
| `/ticket PROJ-XXX` | Full ticket pipeline: implement → QA → Jira → vault |
| `/ship <description>` | Standalone ship: plan → implement → QA → docs → PR |
| `/qa-fix PROJ-XXX` | Fix QA-returned ticket + demo issues, re-verify |
| `/epic PROJ-XXX` | Run all tickets in an epic sequentially |
| `/sprint-release [PROJ-XXX]` | Release notes → PRs → Jira transitions |
| `/deploy` | Reset staging branch, merge all epic branches, push |
| `/todos [sprint name]` | Regenerate Todos.md from Build-Plans (fast, no LLM) |

---

## Tech stack

- **Claude Code** — agent orchestration, slash commands, MCP integration
- **Atlassian MCP** — bidirectional Jira integration
- **Obsidian** — vault (plain Markdown files, works without Obsidian)
- **Python 3** — `generate-todos.py` (stdlib only, no deps)
- **GitHub CLI** — PR creation in `/sprint-release`
- **Git worktrees** — parallel epic branches
