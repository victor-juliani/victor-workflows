# Deliverables Map

Copy from `assets/scaffold/` preserving relative paths, then adapt to the target repository.

Do not blind-copy the entire scaffold into a mature repo. Use the files below as source material and merge with existing conventions.

## Core Shared Docs

- `docs/agent-handbook.md`
  When: Always for non-trivial repos.
  Purpose: Shared onboarding, repo map, commands, boundaries, and validation notes for Claude Code.
  Update rule: Fill with repo facts from the audit. Do not leave generic placeholders in a real project.

- `docs/engineering-workflow.md`
  When: When workflow rules are missing, scattered, or stale.
  Purpose: Centralize issue, branch, worktree, PR, commit, validation, and review rules.
  Update rule: If `CONTRIBUTING.md` already owns this, move only the missing pieces there or link the docs together. Use this file as the source of truth for the `.worktrees/` convention when the repo uses worktrees.

- `docs/testing-strategy.md`
  When: Always for code repositories with automated tests or with a clear need for them.
  Purpose: Make the repository's stack family, default suite mix, smoke policy, fixtures, and validation commands explicit.
  Update rule: Tie every section to the detected stack, the real test layout, and the repo-local commands. Do not leave this generic in a real project.

- `docs/documentation-standards.md`
  When: Always for non-trivial repos used by humans and agents.
  Purpose: Define the canonical documentation system, wrapper policy, source-of-truth order, and documentation update triggers.
  Update rule: Align this file with the repo's actual docs, ADRs, runbooks, and API references instead of inventing a parallel system.

## Repo Hygiene

- `.gitignore`
  When: Always.
  Purpose: Keep stack-specific generated files, secrets, caches, and local worktree directories out of version control noise.
  Update rule: Create or update it from the detected stack and local tooling. Ensure `.worktrees/` is ignored when using the internal worktree convention.

## Agent-Specific Wrappers

- `CLAUDE.md`
  When: When Claude Code parity is needed, already exists, or the repo is clearly used by Claude Code too.
  Purpose: Claude Code entry point pointing to the same shared docs.
  Update rule: Keep it thin without duplicating repo knowledge. Do not duplicate the worktree convention here.

## GitHub Templates

- `.github/ISSUE_TEMPLATE/config.yml`
  When: When GitHub issue forms are being used or added.
  Purpose: Enable or constrain issue creation paths.
  Update rule: Tune it to the repo host reality. If the repo is not confirmed to live on GitHub yet, create it only when the user wants GitHub scaffolding.

- `.github/ISSUE_TEMPLATE/bug-report.yml`
- `.github/ISSUE_TEMPLATE/feature-request.yml`
- `.github/ISSUE_TEMPLATE/task.yml`
  When: When issue intake is missing or too loose.
  Purpose: Give human contributors and AI reviewers structured problem statements, acceptance criteria, and evidence.
  Update rule: Align labels, vocabulary, and required fields with the actual team workflow.

- `.github/pull_request_template.md`
  When: When PR expectations are missing or incomplete.
  Purpose: Enforce linked issue, draft-vs-ready state, validation notes, risk disclosure, and reviewer focus.
  Update rule: Align sections with the actual release and review flow.

## Commit Scaffolding

- `.gitmessage.txt`
  When: When no commit template exists.
  Purpose: Provide a conventional-commit-friendly commit scaffold with validation and issue refs.
  Update rule: After creating it, suggest `git config commit.template .gitmessage.txt` if the repo has no local commit template configured yet.

## Update Strategy

- Prefer update over replace when a file already exists.
- Preserve the repo's language and naming.
- Align wrappers, shared docs, and templates in the same change so they do not drift immediately.
- Make `docs/testing-strategy.md` and `docs/documentation-standards.md` agree with `docs/engineering-workflow.md`.
- Report both confirmed rules and suggested rules in the final handoff.
