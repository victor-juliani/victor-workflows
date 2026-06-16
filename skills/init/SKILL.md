---
name: init
description: Use when starting in an unfamiliar repository or bootstrapping a new one for Claude Code. This skill performs an initial repo check-up, reads existing markdown documentation before editing, creates or updates shared agent onboarding docs plus CLAUDE.md, audits issue and PR templates and commit-message scaffolding, checks workflow conventions, and leaves the repository ready for future AI coding work.
user-invocable: true
---

# Init

Use this skill to do the first repository x-ray before implementation. The goal is to understand the repo first, then leave a reusable onboarding and workflow layer that future agents can trust.

## Cross-Cutting Methodology Skills

If these skills exist locally, use them during init:

- `testing-strategy`
  - to classify the repository test model by stack family and to seed `docs/testing-strategy.md`
- `agent-docs`
  - to define the canonical documentation system and to seed `docs/documentation-standards.md`

## Non-Negotiables

- Read before writing. Start with existing docs and markdown files, not guesses.
- Prefer updating established repo conventions over replacing them wholesale.
- Keep shared instructions tool-neutral. Put shared content in `docs/agent-handbook.md`, `docs/engineering-workflow.md`, `docs/testing-strategy.md`, and `docs/documentation-standards.md`. Keep `CLAUDE.md` as a thin wrapper.
- `CLAUDE.md` is the Claude Code wrapper. Everything else you create should stay tool-neutral and reusable unless the repo already uses a different convention.
- Do not invent Git remotes, issue IDs, deployment steps, or workflow rules. If there is no remote, ask the user to create one and share it.
- If the repo is effectively empty, do not fabricate architecture or commands. Bootstrap the reusable templates and leave explicit placeholders where project facts are still unknown.
- When the repository uses Git worktrees, prefer creating them inside `<repo-root>/.worktrees/`. Do not default to sibling directories outside the project.
- Document the worktree convention in shared docs, preferably `docs/engineering-workflow.md`. Do not duplicate the rule in `CLAUDE.md`.
- Establish a repository test strategy and documentation system during init. Do not leave either implicit.
- Always verify `.gitignore`. Create or update it during init so it matches the current stack, generated artifacts, local secrets, and the `.worktrees/` convention.

## Quick Start

1. Set the repository root. If inside a Git repo, prefer `git rev-parse --show-toplevel`.
2. Run the probe:

```bash
python3 ~/.claude/skills/init/scripts/repo_probe.py --root "<repo-root>" --format markdown
```

3. Read the `priority_reads` from the probe output before editing anything.
4. Use [the audit checklist](references/audit-checklist.md).
5. Use `testing-strategy` and `agent-docs` when available to classify the stack family, the repository test model, and the canonical documentation system.
6. Use [the deliverables map](references/deliverables.md) to decide what to create or update.
7. Update or create only the files needed to make the repository agent-ready.

## Workflow

### 1. Run the Repo X-Ray

Use `scripts/repo_probe.py` first. It surfaces:

- repo root and Git state
- markdown docs and priority reads
- tech-stack signals from manifests and config files
- issue, PR, and commit template presence
- workflow signals from docs and CI files
- recommended next actions

Do not treat the probe as a substitute for reading. It is an index and a gap detector.

### 2. Read Existing Docs Before Editing

Read the highest-signal docs first:

1. `README.md`
2. `CONTRIBUTING.md`
3. `CLAUDE.md`
4. workflow or architecture docs named by the probe
5. other root and `docs/` markdown files relevant to the stack or delivery flow

When docs disagree with the codebase, verify against manifests, scripts, CI files, top-level directories, and current file paths before you declare the docs stale.

### 3. Classify the Repository

Choose one mode:

- `existing project`: real code, manifests, workflows, or architecture already exist
- `empty or near-empty bootstrap`: almost no product code or repo-specific docs exist yet

For an existing project, update docs and templates to match reality.

For an empty repo, create the reusable baseline and leave clear placeholders rather than fake detail.

Also classify the repository's primary stack family and documentation system:

- web frontend
- backend API or services
- full-stack monolith or BFF
- mobile
- libraries or SDKs
- data pipelines
- LLM or agent systems

Use that classification to decide the test strategy baseline and which documentation surfaces must exist.

### 4. Establish Testing and Documentation Standards

- Use `testing-strategy` when available to create or update `docs/testing-strategy.md`.
- Use `agent-docs` when available to create or update `docs/documentation-standards.md`.
- Make these files agree with the actual stack, commands, suites, smoke expectations, and source-of-truth document layout.
- Record which docs are canonical for onboarding, workflow, runbooks, ADRs, API references, and troubleshooting.
- Document the rule that code-changing feature and bug work must update relevant repository tests and relevant documentation before completion.

### 5. Update or Create Deliverables

Use `assets/scaffold/` as the source of truth for the default files. Preserve relative paths when copying or adapting.

Always consider these files:

- `docs/agent-handbook.md`
- `CLAUDE.md`
- `docs/engineering-workflow.md`
- `docs/testing-strategy.md`
- `docs/documentation-standards.md`
- `.gitignore`
- `.github/ISSUE_TEMPLATE/config.yml`
- `.github/ISSUE_TEMPLATE/bug-report.yml`
- `.github/ISSUE_TEMPLATE/feature-request.yml`
- `.github/ISSUE_TEMPLATE/task.yml`
- `.github/pull_request_template.md`
- `.gitmessage.txt`
- `.atualizar-docs.json`

Conditionally consider these files:

- `README.md` or `CONTRIBUTING.md` when they are missing or contradicted by the repo audit
- `CHANGELOG.md` (Keep a Changelog format) when the project will cut versioned releases — the `release-workflow` skill expects this convention; seed it with an `Unreleased` section

Do not blind-copy the scaffold into a mature repo. Merge with existing files and preserve repo terminology.

For `.gitignore`, do not use a generic one-size-fits-all file. Derive it from the detected stack and local tooling, and ensure `.worktrees/` is ignored when this convention is in use.

For `.atualizar-docs.json`, write today's date as `last_full_run` and `last_maintenance_run`, with `version: 1`. Example contents: `{"last_full_run": "YYYY-MM-DD", "last_maintenance_run": "YYYY-MM-DD", "version": 1}`. This file is the handoff signal to the `atualizar-docs` skill so its first invocation in this repo runs in MANUTENÇÃO mode and does not duplicate the bootstrap work `init` just performed. Recommend committing this file so the team shares run history. If the team prefers per-developer state, suggest adding it to `.gitignore` instead.

### 6. Handle Workflow Rules Explicitly

Audit whether the repo already defines rules such as:

- issues before implementation
- branch naming
- worktree location and naming
- draft PR by default
- every PR linked to an issue
- conventional commits
- required validation before review
- required repository test updates before completion
- required documentation updates before completion
- review ownership or approval gates

If rules already exist, keep them and tighten the docs only where they drifted from reality.

If rules do not exist, suggest documenting them in `docs/engineering-workflow.md` or `CONTRIBUTING.md`. Use the scaffold defaults as the baseline recommendation:

- open PRs in draft until scope and validation are ready
- keep each PR linked to an issue or tracked task
- create Git worktrees under `.worktrees/` inside the repository root
- use conventional commits
- include verification notes in PRs
- require code-changing work to update relevant automated tests
- require code-changing work to update relevant documentation

### 7. Special Case: Missing Git Remote

If the repo has no remote:

- mention that clearly in the report
- ask the user to create the remote and share it
- avoid assuming GitHub is definitely the host unless other repo evidence already proves it

You may still create agent docs and a local commit template. Create `.github/` templates only when GitHub is already the obvious target or the user asks for them anyway.

## Portability Rules

Keep these files tool-neutral:

- `docs/agent-handbook.md`
- `docs/engineering-workflow.md`
- `docs/testing-strategy.md`
- `docs/documentation-standards.md`
- `.github/ISSUE_TEMPLATE/*`
- `.github/pull_request_template.md`
- `.gitmessage.txt`

Use `docs/engineering-workflow.md` as the canonical place for the worktree-location rule.

Keep the wrapper thin:

- `CLAUDE.md` for Claude Code

Shared repo knowledge belongs in the shared docs, not duplicated in the wrapper.

## Updating Existing Docs

When you update docs, tie every correction to evidence from the current repo:

- commands must match the real package manager or task runner
- directory maps must match current paths
- setup docs must match actual env files, services, and scripts
- workflow docs must match current CI and review practice
- test strategy docs must match the real stack family, suite mix, smoke expectations, and validation commands
- documentation standards must match the repo's actual canonical doc layout and update triggers
- worktree instructions must point to `.worktrees/` when the repo uses worktrees
- `.gitignore` must cover stack-specific outputs, tool caches, secrets, and `.worktrees/`

If a document is already correct, leave it in place and note that it was verified.

## Output Contract

When you finish, report:

- repo classification
- primary stack family
- docs and markdown files reviewed
- key stack and workflow signals found
- testing strategy docs created or updated
- documentation-system docs created or updated
- files created
- files updated
- rules confirmed from existing docs
- rules only suggested because they were missing
- blockers or follow-ups, especially a missing remote

## References

- [Audit Checklist](references/audit-checklist.md)
- [Deliverables Map](references/deliverables.md)
- [Gitignore Guidelines](references/gitignore-guidelines.md)
