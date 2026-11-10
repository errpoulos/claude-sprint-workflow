---
name: project-kit
description: |
  Reference for the Project Knowledge Kit — the small set of files under the project's Kit dir
  (`$KITS_DIR/<project-branch>/`) that is the single source of truth for a large project
  (PROJECT.md, STATUS.md, DECISIONS.md, QUESTIONS.md, brd/, briefs/, log/). Defines each file's
  job, format, size cap, ID scheme, who may write it, and how to read it cheaply.

  Load this before reading or writing any Kit file, and whenever a command (/project-init, /intake,
  /checkpoint, /brief, /reconcile, /where-are-we, /project-fix) or the coordinator skill says
  "per the project-kit skill". Also use when asked "where is X documented", "what was decided
  about X", "is X still open", or to find the project's docs.
---

# Project Knowledge Kit

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `KITS_DIR`. File missing, or a key absent from it → run the `workflow-setup` skill for those keys, then continue. A key present but empty was skipped on purpose: skip the step that needs it and say so.

`<project-kit skill dir>` = this skill's own folder (the base directory shown when the skill loads). Templates: `<project-kit skill dir>/templates/` · scripts: `<project-kit skill dir>/scripts/`.

## 1. Finding the Kit

**Kit dir.** The Kit lives in its own git repo at `$KITS_DIR/<project-branch>/`. It is versioned
but never merged into the release branch, so it cannot ship and cannot be lost with a worktree.
Everywhere else, "the Kit" and paths like `briefs/<KEY>.md` mean relative to the Kit dir. Find
it, in order:
1. `CLAUDE.local.md` at the worktree root — its `@<kit dir>/PROJECT.md` import names it.
2. `ls $KITS_DIR/*/PROJECT.md`; pick the one whose folder name matches the project branch.
3. If none exists, the project has no Kit — say so and suggest `/project-init <name>`. Do not
   invent one mid-task.

## 2. Files, jobs, rules

| File | Job | Write rule | Cap |
|---|---|---|---|
| `PROJECT.md` | Entry point: goal, read order, branches/worktrees, env pointer, **document register** | Edit in place; rarely changes | ~150 lines |
| `STATUS.md` | Where we are now: one row per ticket + blockers + next actions | **Rewrite rows, never append history** (history goes to `log/` at `/checkpoint`). One line per cell. No hand-kept counts | ~80 lines |
| `DECISIONS.md` | Every decision, requirements delta, scope call, plan erratum | **Append-only.** Never edit an old row except to fill its `Superseded by` cell | grows |
| `QUESTIONS.md` | Open questions blocking or shaping work | Open table on top (each row has an owner role and a due date); when answered, move the row to `## Answered` with `→ D-###` | ≤ ~40 open |
| `brd/BRD-vN.md` | The requirements doc (BRD, PRD, spec) as markdown with numbered `§` sections | Written once per version by `brd-analyst`; never hand-edited | — |
| `briefs/<KEY>.md` | Self-contained work order for one ticket — **frozen** after the coordinator writes it | Coordinator/`/brief` only; workers never edit it | ≤ ~60 lines |
| `briefs/<KEY>.result.md` | The worker's report (commits, `Browser-verified`, caveats, new facts) | Worker writes it (template `brief-result.md`); coordinator reads it | 1/ticket |
| `RELEASE-CHECKLIST.md` | Release dates, open decisions, open sign-offs (owner + question only), build, environments | Coordinator, updated weekly | — |
| `log/YYYY-MM.md` | Narrative session journal | Append-only, newest entry at **bottom** | — |

**Writers.** In a coordinated workspace only the coordinator (or the `librarian` agent it calls)
writes STATUS / DECISIONS / QUESTIONS / PROJECT. Workers write code + their `<KEY>.result.md`
only. Solo sessions (no coordinator) may write the Kit via `/intake` and `/checkpoint`.

**Never** create a new tracking doc (todo list, handoff, open-questions file, plan copy) outside
the Kit. If something doesn't fit, it's a DECISIONS row, a QUESTIONS row, a STATUS row, or a log
entry. Older pre-Kit docs listed in the PROJECT.md register as `superseded` are history only.

## 3. ID schemes and formats

### DECISIONS.md
```
| ID | Date | Type | Decision | Source | Supersedes | Superseded by | Impacts |
|---|---|---|---|---|---|---|---|
| D-001 | 2026-01-12 | Decision | <one sentence, testable> | Product (demo 01-12) · arrived 2026-01-12 | — | — | PROJ-916 |
```
- `Type` ∈ `Decision` · `BRD-delta` (requirement differs from the requirements doc — cite `§x.y`)
  · `Scope` (in/out) · `Errata` (engineering plan was wrong — cite plan section) · `Approval-ref`.
- `Approval-ref` rows are **pointers only**: "<role> ruling <ref/doc link>, dated …" — for legal,
  security, privacy or compliance sign-offs. Agents never write such a conclusion of their own,
  and never record a chat statement as one. Unresolved items are QUESTIONS rows owned by that role.
- `Source` is a role/meeting/ticket, never a person's name, followed by `· arrived YYYY-MM-DD`
  (the date the fact reached the team, so intake latency can be measured).
- When the owner picks between options, the Decision text restates the chosen option's content in
  words, not just its letter (a misread "A" vs "B" costs a build and a revert).
- Next ID = highest existing D-### + 1. Zero-pad to 3.

### QUESTIONS.md
```
## Open
| ID | Raised | Owner (role) | Due | Question | Blocks | Context |
|---|---|---|---|---|---|---|
| Q-001 | 2026-01-12 | Product | 2026-01-26 | <question> | PROJ-1010 | §6.1, D-014 |

## Answered
| ID | Question | Answer → |
|---|---|---|
| Q-000 | … | D-022 (2026-01-13) |
```

### STATUS.md
```
_Last rewritten: YYYY-MM-DD by <session/agent>_

## Tickets
| Key | Title | State | Branch/worktree | Blocker (key) | Next |
|---|---|---|---|---|---|

## Blockers (cross-ticket)
## Next 3 actions          <- exactly three
## In flight
| Worker/tab | Brief | Worktree | Model | Started |
Lane holder (dev server / verifier / E2E suite): <who>
Capacity: <usage-limit notes>
```
`State` ∈ `todo · briefed · blocked-on-Q · in-progress · in-review · qa-ready · on-qa · qa-returned · done · blocked`.
`blocked-on-Q`: the governing rule is still an open QUESTIONS row; no worker is started on it.
`qa-ready` for a UI ticket requires `Browser-verified: yes` in its result file, or the owner's explicit acceptance of PARTIAL.
A STATUS cell is one line: key, state or a short phrase. Detail goes in the brief, result file or log.

### Log entry (`log/YYYY-MM.md`)
```
### YYYY-MM-DD — <KEY or topic> (<session name>)
- Did: …
- Commits: <sha> <subject>
- New facts → intake: D-0xx, Q-0xx (or "none")
```

## 4. Reading cheaply (context budget)

Default read order — stop as soon as you have what you need:
1. `PROJECT.md` and `STATUS.md` (usually already loaded via `CLAUDE.local.md`).
2. For a specific ticket: `briefs/<KEY>.md`, then `grep -n "<KEY>" DECISIONS.md QUESTIONS.md`.
3. For a topic: `grep -n -i "<term>" DECISIONS.md` — read only matching rows. **Latest
   non-superseded row wins.** Follow `Superseded by` to the end of the chain.
4. For requirements: `grep -n "^#" brd/BRD-vN.md` for the outline, then read only the cited `§`.
   Highest N is current; never read the source `.docx`/`.pdf`.
5. `log/` only when the user asks about history or a decision's backstory. Never load whole months.

Precedence when sources disagree: **DECISIONS (latest, non-superseded) > requirements doc >
engineering plan > log > anything else**. Errata rows override the plan section they cite. If a
conflict can't be resolved by this order, stop and ask — don't pick silently.

## 5. Size caps & hygiene

If a write would push STATUS past ~80 lines or PROJECT past ~150, move detail to `log/` (or
collapse done tickets into one "Done" line) as part of the same write. `/reconcile` enforces this
weekly. Never paste credentials into any Kit file — reference the file that holds them by path.

## 6. Standing rules for workers

The list lives in `templates/brief.md` ("Standing rules") and is copied into every brief; edit it
there to fit your project. Scripts for workers and the coordinator live in `scripts/`:
- `new-worker-worktree <KEY> <slug>` — creates the worker worktree, runs `$WORKTREE_SETUP_CMD` in
  it, copies `CLAUDE.local.md`, and reports which worktree the dev server serves.
- `preflight [<base>]` — run before `/checkpoint`: wrong base, oversized or line-ending-flipped
  files, sensitive untracked paths, `$LINT_CMD`.

## 7. Promoting corrections
At `/checkpoint`, a correction the owner gave that applies to every worker (for example "never
`git add` a folder") goes into the brief template's Standing rules, not only into memory.
