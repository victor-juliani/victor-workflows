# Agent Handbook

This is the shared onboarding layer for AI coding agents in this repository. Keep project facts here. Keep `CLAUDE.md` thin and agent-specific.

## Project Snapshot

- Product or service: `[describe what this repo ships]`
- Primary users or operators: `[who uses it]`
- Current maturity: `[prototype | active development | production]`
- Primary languages and frameworks: `[fill from manifests and repo layout]`

## Read Order

1. `README.md`
2. `CONTRIBUTING.md`
3. `docs/engineering-workflow.md`
4. architecture, ADR, or design docs
5. the nearest agent wrapper for the current tool

## Repository Map

| Path | Purpose | Notes |
| --- | --- | --- |
| `/` | `[top-level purpose]` | `[critical notes]` |
| `src/` | `[main application code]` | `[important entrypoints]` |
| `tests/` | `[test suites]` | `[how they are organized]` |
| `docs/` | `[documentation]` | `[which files matter most]` |

Replace or expand the table after the repo audit. Remove rows that do not apply.

## Core Commands

- Install: `[exact command]`
- Start locally: `[exact command]`
- Test: `[exact command]`
- Typecheck or lint: `[exact command]`
- Build: `[exact command]`

## Validation Expectations

- Minimum checks before asking for review: `[fill from repo workflow]`
- Risky areas that need extra validation: `[fill from repo audit]`
- Required screenshots, fixtures, or logs: `[fill if applicable]`

## Architecture Notes

- Main runtime or deployment shape: `[service, app, package, monolith, monorepo, etc.]`
- Key integrations: `[APIs, queues, databases, cloud services]`
- State or data boundaries that are easy to break: `[fill from repo audit]`

## Change Boundaries

- Areas safe for isolated edits: `[fill from repo audit]`
- Areas that usually require coordinated changes: `[fill from repo audit]`
- Generated files or directories to avoid editing directly: `[fill from repo audit]`

## Open Questions

- `[record any unresolved repo ambiguity discovered during init]`
