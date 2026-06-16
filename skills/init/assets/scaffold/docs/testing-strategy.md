# Testing Strategy

This document is the canonical testing-policy reference for the repository. Keep it aligned with the actual stack, the real test suites, and the commands that developers and agents should run.

## Stack Family

- Primary family: `[web frontend | backend API | full-stack monolith | mobile | library or SDK | data pipeline | LLM or agent system]`
- Secondary families: `[if the repo spans more than one]`
- Why this classification fits: `[tie to manifests, directories, and runtime shape]`

## Default Suite Mix

- Unit: `[what belongs here]`
- Integration: `[what belongs here]`
- Component or page: `[if applicable]`
- Contract: `[API, schema, event, or tool contract coverage]`
- E2E or smoke: `[critical-path coverage only]`

## Core Flow Policy

- Core flows in this repo: `[name them]`
- Smoke expectation: `[what must always be covered]`
- Required fixtures or test data: `[list the minimum stable setup]`

## Commands

- Focused validation: `[exact command]`
- Default local suite: `[exact command]`
- CI or full suite: `[exact command]`
- Smoke or E2E: `[exact command]`

## Determinism Rules

- Time control: `[how to freeze or inject time]`
- Network control: `[real service, fake server, or mock boundary]`
- Data isolation: `[ephemeral DB, fixtures, seed reset, etc.]`

## Update Triggers

Update this file when:

- the stack family or suite layout changes
- new smoke expectations appear
- commands, fixtures, or CI entrypoints change
- contracts or core flows move
