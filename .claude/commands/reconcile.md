You run the weekly drift check for a project's Knowledge Kit (~10 minutes). You find drift and propose one batch of fixes; you don't change code.

> **Config:** `$NAME` values come from `${CSW_CONFIG:-~/.config/claude-sprint-workflow/config.env}` — read it first. Uses: `TRACKER`. File missing, or a key absent from it → run the `workflow-setup` skill for those keys, then continue. A key present but empty was skipped on purpose: skip the step that needs it and say so.

## Arguments

`$ARGUMENTS` = optional `--apply` to apply the non-destructive fixes without asking.

Load the `project-kit` skill; find the Kit. Delegate the mechanical pass to the `librarian` agent with this checklist, then review its report.

## Checks

1. **Tracker vs STATUS** — every STATUS key's tracker status (read-only; skip if `TRACKER=none`); every child of the epic(s) in PROJECT.md is present in STATUS.
2. **Git vs STATUS** — tickets marked `in-progress`/`briefed` with no commits in 7 days; commits with keys not in STATUS; worker branches merged but brief still active (`git branch --merged <project-branch>`).
3. **DECISIONS integrity** — duplicate IDs, `Supersedes` without matching `Superseded by`, rows missing Source or Type, rows that state a legal/security/compliance conclusion instead of pointing to a written ruling (`Approval-ref`).
4. **QUESTIONS** — open > 14 days (list owner role → candidates to chase), answered ones still in Open, blocking questions whose ticket is already done.
5. **Briefs** — `<KEY>.result.md` written but STATUS not updated; result-file "New facts" not yet in DECISIONS/QUESTIONS.
6. **Size caps** — STATUS > 80 lines or any STATUS cell with more than one line of text, PROJECT > 150, open questions > 40, hand-kept counts in STATUS/PROJECT that disagree with the files (brief count, decision count).
6b. **Open questions overdue** — Due date passed, or no owner/due; list owner role to chase.
6c. **Kit in git** — the Kit dir is a git repo with no uncommitted Kit files, and is not reachable from the release branch.
6d. **Release checklist** — dates in RELEASE-CHECKLIST.md match PROJECT.md; the environment-parity table has a check date within 7 days from the project midpoint on; sign-off rows list owner and question only.
7. **Register** — docs in the Kit folder (or notes hub) not in PROJECT.md's register; register entries pointing at missing files; duplicate copies of the same doc (by name) in repo and notes folder.
8. **Log rollover** — entries for a past month in the current month's file.

## Output

One table: check · finding · proposed fix · destructive? Non-destructive fixes (STATUS rows, register entries, back-links, rollover, collapsing done tickets) → apply after one confirmation (or immediately with `--apply`). Destructive ones (deleting/moving docs, notes-folder copies) → list only; the user does those. Tracker mismatches → draft text only.

At project end also run the workflow-files check: no skill step refers to a skill, command or agent that is not installed; the config has no missing key that a used command needs.

Finish with a log entry: `reconcile: N fixes applied, M flagged`.
