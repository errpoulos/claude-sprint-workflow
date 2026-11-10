# {{KEY}}: {{title}}

> FROZEN work order (≤ ~60 lines). Workers never edit this file. They write their report to
> `{{KEY}}.result.md` next to it (template: `brief-result.md`).

**Worktree/branch:** `{{worktree path}}` on `{{branch}}` (base: `{{project-branch}}`)
**Result file:** `{{kit dir}}/briefs/{{KEY}}.result.md` (absolute path)
**Read first:** `{{kit dir}}/PROJECT.md`, {{D-### rows}}, {{requirements §}}, {{code paths}}
**Model:** {{sonnet | opus}} — {{one-line reason}}
**Ticket:** {{KEY}} — {{one-line summary}}
**Governing rule:** {{D-###/requirements § that pins the behavior — or "NONE: do not start, see Q-###"}}

## Problem / root cause
{{what is wrong or missing; root cause if known; which layer(s)}}

## Scope
- {{in scope}}

## Do NOT touch
- {{files/areas owned by other briefs; unrelated uncommitted changes}}

## Tests this may break
- {{E2E or unit tests that assert the old behavior — or "none known"}}

## Acceptance (Verifier checks these)
- [ ] Go to {{page}}, do {{action}}, confirm {{result}}
- [ ] Role coverage: {{roles}}

## Standing rules (apply to every brief)
- Stage files by name; never `git add .`, `-A` or a whole folder. Never stage env files,
  credentials, or anything from the Kit.
- Preserve each file's line endings and formatting. Run `preflight` before finishing: a file
  rewritten end to end is a defect.
- Local dev site only (see `CLAUDE.local.md`). Never staging or production. No credentials in
  chat, files, commits or the tracker.
- Not part of this build (pre-existing on the main branch)? Do not fix; list it under "New facts"
  in the result file.
- A question the Kit already answers (grep DECISIONS, read the requirements §) is work, not a question.
- No tracker posts. No push unless this brief says so.
- UI change: open the page in a browser. Green tests do not prove a UI works.

## Exit criteria
Committed on `{{branch}}` with `{{KEY}}:` prefix · `preflight` clean · result file written
(including `Browser-verified:` and `Roles checked:` for UI changes) · then `/checkpoint`.
