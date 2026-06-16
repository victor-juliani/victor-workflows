# Documentation Standards

This document defines the canonical documentation system for the repository. Use it to keep humans and agents aligned on where information belongs and when docs must be updated.

## Source of Truth Order

Use this order when docs disagree:

1. `README.md`
2. `docs/engineering-workflow.md`
3. `docs/testing-strategy.md`
4. `docs/agent-handbook.md`
5. runbooks, ADRs, API docs, and other specialized references
6. agent wrappers

## Canonical Homes

- Project overview and quickstart: `README.md`
- Workflow rules: `docs/engineering-workflow.md`
- Shared agent onboarding: `docs/agent-handbook.md`
- Test policy: `docs/testing-strategy.md`
- Durable architecture decisions: `docs/adr/`
- Operations and troubleshooting: `docs/runbooks/`
- Tool-specific wrappers: `CLAUDE.md`

## Wrapper Policy

- Keep `CLAUDE.md` thin.
- Put shared repository knowledge in shared docs.
- Link outward instead of duplicating rules.

## Update Triggers

Update documentation when a change affects:

- user-visible behavior
- setup, environment, or local commands
- workflow or review rules
- test commands, suites, or smoke expectations
- APIs, schemas, contracts, or events
- operations, troubleshooting, or runbooks
- architecture or durable decisions

## Formatting Rules

- Prefer stable headings and short tables.
- Use real paths, real commands, and real env var names.
- Remove or replace placeholders during init for real repositories.
