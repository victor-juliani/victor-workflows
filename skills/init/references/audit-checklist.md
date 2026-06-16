# Audit Checklist

Use this checklist after `scripts/repo_probe.py` produces the initial x-ray.

## 1. Read Before Writing

Start with the probe output, then read:

1. `priority_reads`
2. other root markdown files
3. `docs/` markdown relevant to architecture, delivery flow, operations, testing strategy, or documentation standards
4. manifests and workflow files referenced by the docs

Useful commands:

```bash
rg --files -g '*.md' -g '*.mdx' "<repo-root>"
rg -n "draft PR|draft pull request|Conventional Commit|closes #|fixes #|resolves #" "<repo-root>"
sed -n '1,220p' "<repo-root>/.gitignore"
git remote -v
git config --get commit.template
```

## 2. Verify Whether Docs Are Current

Only call a doc stale when repo evidence disagrees.

Common drift patterns:

- the docs mention `npm` but the repo uses `pnpm`
- the docs describe directories or services that no longer exist
- setup instructions omit required services, env files, or generators
- workflow docs mention rules that are missing from current CI or templates
- PR rules say one thing while the actual template or issue flow says another

Check the docs against:

- root manifests and lockfiles
- package or task-runner scripts
- CI files in `.github/workflows/`
- top-level directories and app names
- deployment, infra, and env configuration

## 3. Classify the Repo

Treat it as an `existing project` when you find:

- real source code
- language manifests or lockfiles
- CI or deployment files
- docs that describe an actual product or system

Treat it as `empty or near-empty` when you find:

- only Git metadata, placeholders, or minimal docs
- almost no code or stack signals
- no trustworthy commands or architecture yet

For empty repos, keep templates real but project facts explicitly blank.

## 4. Audit Governance and Delivery Flow

Check whether the repo already defines:

- issue-first work
- branch naming conventions
- worktree location or naming conventions
- draft PR by default
- PRs linked to issues or tracked tasks
- conventional commits
- validation expectations before review
- repository test update expectations
- documentation update expectations
- required reviewer or ownership rules

Look in:

- `README.md`
- `CONTRIBUTING.md`
- `docs/engineering-workflow.md`
- `.github/workflows/`
- `.github/ISSUE_TEMPLATE/`
- `.github/pull_request_template.md`

If a rule exists, preserve it and align templates to it.

If it does not exist, suggest it and use the scaffold defaults as a proposed baseline.

Worktree default for repos that use them:

- create worktrees inside `<repo-root>/.worktrees/`
- avoid creating sibling directories outside the project root
- document naming if the team already uses a stable pattern
- keep the rule in shared workflow docs rather than duplicating it across agent-specific wrappers

## 5. Handle Missing Remote Carefully

If there is no `git remote`:

- state that clearly in the final report
- ask the user to create the remote and share it
- avoid pretending host-specific automation is already confirmed

You may still create:

- shared agent docs
- `.gitmessage.txt`

Create GitHub-specific files under `.github/` only when GitHub is already the obvious target or the user explicitly wants GitHub scaffolding.

## 6. Verify `.gitignore`

Check whether `.gitignore` exists and whether it matches the actual repo.

Look for missing coverage in:

- dependency directories
- build outputs
- test and coverage artifacts
- local env and secret files
- editor and OS noise
- local tool caches
- `.worktrees/`

If `.gitignore` is missing, create one based on the detected stack and repo tooling. Do not paste a generic template that ignores unrelated ecosystems.

If `.gitignore` exists, update it conservatively:

- preserve repo-specific comments and ordering when reasonable
- add only the entries justified by the current stack and local workflow
- ensure `.worktrees/` is ignored when the repo uses or will use the preferred internal worktree layout

Use [the gitignore guidelines](gitignore-guidelines.md) when deciding what to add.

## 7. Apply the Deliverables

Use `assets/scaffold/` as source material.

Rules:

- merge into mature repos instead of replacing existing files
- keep repo facts in shared docs
- keep agent wrappers thin
- create or update `docs/testing-strategy.md` and `docs/documentation-standards.md` when the repo is non-trivial
- update `README.md` or `CONTRIBUTING.md` when they are missing critical information and the repo evidence is clear enough to fix them
- if a file is already good, leave it and report that it was verified

## 8. Suggest Extras When Helpful

These are optional, not automatic:

- `CODEOWNERS`
- `SECURITY.md`
- `LICENSE`
- `.editorconfig`
- pre-commit hooks or formatting automation
- CI coverage for the default validation path

Suggest them when the repo maturity justifies them and the audit found real gaps.
