# {{PROJECT_TITLE}}

> Entry point for every session on this project. Keep ≤150 lines. Formats: `project-kit` skill.
> Kit location: `{{kit dir}}` (own git repo; never merged into the release branch).

## Goal
{{one-paragraph goal — what ships, for whom}}  _(last verified: {{DATE}})_

## Facts fixed at kickoff (each with its source and date)
- Stack and versions that constrain the work (runtime, database engine): {{value}} — source: {{file/date}}
- Scope boundary (what is in and out): see DECISIONS `Scope` rows {{D-###}}
- Release date and single-vs-staged: see `RELEASE-CHECKLIST.md` Dates
- Data migration shape: {{decided at kickoff, "none", or "open: Q-###"}}
- Capacity and model policy: {{default sonnet; opus only when a brief justifies it; usage-limit notes}}

## Read order
1. This file, then `STATUS.md` (both auto-loaded via `CLAUDE.local.md`)
2. For a ticket: `briefs/<KEY>.md` (frozen) and `briefs/<KEY>.result.md` → `grep <KEY> DECISIONS.md QUESTIONS.md`
3. Requirements: `brd/BRD-v{{N}}.md` (cite §) — never the source file
4. `log/` only for history

Precedence: DECISIONS (latest non-superseded) > requirements doc > engineering plan > log.

## Branches & worktrees
| Purpose | Branch | Worktree | Base |
|---|---|---|---|
| Project integration | `{{project-branch}}` | `{{worktree path}}` | `{{MAIN_BRANCH}}` |
| QA deploy | `{{QA_BRANCH}}` | — | (via /deploy-qa) |

## Tracker
Epic(s): {{keys}} · Board/filter: {{link}}

## Environment
See the "Environment" block in `CLAUDE.local.md` (local only). Credentials are read
from the file path given there — never pasted.

## Document register
| Doc | Location | Status | Notes |
|---|---|---|---|
| Kit: PROJECT/STATUS/DECISIONS/QUESTIONS | `{{kit dir}}/` | **authoritative** | |
| Requirements v{{N}} | `{{kit dir}}/brd/BRD-v{{N}}.md` (+ source file) | **authoritative** | |
| Engineering plan | `{{kit dir}}/{{plan file}}` | reference; corrected by Errata rows | |
| Release checklist | `{{kit dir}}/RELEASE-CHECKLIST.md` | **authoritative** | |
| Notes hub (optional) | `{{NOTES_DIR}}/Projects/{{project}}/{{project}}.md` | links only | |
