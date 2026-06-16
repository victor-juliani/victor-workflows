# Engineering Workflow

This document is the default workflow baseline for the repository. If the project already follows a different process, update this file to reflect reality instead of forcing a new process without agreement.

## Source of Truth

Use this order when workflow docs disagree:

1. `README.md`
2. `CONTRIBUTING.md`
3. this file
4. issue and PR templates
5. agent wrappers

## Work Intake

- Prefer an issue or tracked task before implementation starts.
- Keep problem statements, scope, and acceptance criteria explicit.
- If work begins without an issue, create one or document the equivalent tracking artifact as early as possible.

## Branch and Commit Conventions

- Branch naming: `[confirm project rule or define it here]`
- Worktrees: create them inside `<repo-root>/.worktrees/` when using `git worktree`
- Commit style: conventional commits are the default baseline unless the repo already uses another documented standard.
- Commit messages should explain the user-visible or system-level change, not only the code motion.

## Worktrees

- Preferred location: `<repo-root>/.worktrees/`
- Keep worktrees inside the project instead of creating sibling directories elsewhere on disk.
- If the team uses naming rules, document them here.
- If the repo does not use worktrees, say so explicitly instead of leaving this ambiguous.
- This section is the source of truth for worktree placement for Claude Code workflows.

## Pull Request Rules

- Open PRs in draft by default until scope and validation are ready for review.
- Link every PR to an issue or tracked task.
- Keep PRs focused enough to review in one pass.
- Include validation notes, risks, and rollback considerations.
- Convert from draft only after the planned scope is implemented and the required checks are green or explained.

## Review Expectations

- Call out areas that need reviewer focus.
- Update docs when behavior, setup, or workflow changed.
- Escalate breaking changes, migrations, or data-shape changes explicitly.

## Validation Baseline

- Run the smallest reliable set of checks that proves the change works.
- Prefer repo-local commands over ad-hoc manual verification.
- If a check cannot run, say why and record the blocker in the PR.

## Suggested Defaults

Use these defaults when the repo has no documented workflow yet:

- issue first
- draft PR first
- linked issue required
- worktrees created under `.worktrees/`
- conventional commits
- verification notes required in every PR
