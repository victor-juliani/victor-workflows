# Doc System

Use a canonical documentation system that is easy for humans to scan and easy for agents to trust.

## Core Model

Base the repository on Diataxis plus an operational layer:

- tutorials or onboarding
  - quick starts and first-run guidance
- how-to guides
  - workflow and task guidance
- reference
  - commands, schemas, APIs, env vars, and stable technical facts
- explanation
  - ADRs, architecture notes, and why the system works this way
- operational layer for agents
  - shared onboarding, workflow rules, testing strategy, and documentation standards

## Canonical Shared Docs

Prefer these homes unless the repository already has a stronger documented convention:

- `README.md`
  - project overview, quickstart, links outward
- `docs/agent-handbook.md`
  - repository map, commands, boundaries, validation expectations, gotchas
- `docs/engineering-workflow.md`
  - issue, branch, worktree, PR, review, and validation rules
- `docs/testing-strategy.md`
  - stack family, required suites, smoke policy, commands, fixtures
- `docs/documentation-standards.md`
  - doc taxonomy, source-of-truth rules, update triggers, wrapper policy
- `docs/adr/`
  - durable technical decisions
- `docs/runbooks/`
  - operational procedures, incidents, recovery

## Wrapper Policy

Keep the wrapper thin:

- `CLAUDE.md`
  - Claude Code entry point

The wrapper should link to shared docs, not restate the repository.

## Update Triggers

Update docs when a change affects:

- user-visible behavior
- setup, environment, or local commands
- repository workflow or review rules
- test commands, suites, or smoke expectations
- APIs, schemas, events, or shared contracts
- operations, runbooks, or troubleshooting
- architecture, ownership boundaries, or durable decisions

If the change is code-only in appearance but alters any of the above, documentation updates are still required.

## Agent-Friendly Formatting

Prefer:

- stable headings
- short tables for maps and command lists
- direct links between source-of-truth docs
- explicit update triggers
- real commands and paths

Avoid:

- duplicate workflow rules in many files
- long prose without headings
- stale examples that were not checked against the repo
