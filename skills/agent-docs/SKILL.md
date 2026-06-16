---
name: agent-docs
description: Use when defining, auditing, or updating repository documentation for agent-driven coding workflows, especially during init and after code changes that affect behavior, setup, or workflow.
---

# Agent Docs

Use a canonical documentation system that humans and agents can both trust. Prefer Diataxis-style structure plus a thin operational layer for agent workflows.

## Non-Negotiables

- Every code-changing feature or bug must leave the repository with relevant documentation file changes.
- One subject should have one canonical home. Avoid duplicated workflow rules across wrappers.
- Commands, paths, env vars, screenshots, and examples must match repository reality.
- Keep `CLAUDE.md` thin. Shared knowledge belongs in shared docs.
- Prefer stable headings such as `Purpose`, `Source of Truth`, `Commands`, `Validation`, `Gotchas`, and `Update Triggers`.

## Quick Start

1. Read [the doc system reference](references/doc-system.md).
2. Map the canonical docs that already exist.
3. Decide which documentation surfaces the current change affects.
4. Update canonical docs instead of adding parallel notes.
5. If a code change does not update relevant documentation, block completion and say what is still missing.

## Required Doc Surfaces

- `README.md` for project overview and quickstart
- `docs/engineering-workflow.md` for workflow rules
- `docs/agent-handbook.md` for shared agent onboarding
- `docs/testing-strategy.md` for repository test policy
- `docs/documentation-standards.md` for the repository doc system and update rules
- ADRs, runbooks, API docs, operator docs, and troubleshooting docs when the change touches them

## Workflow Integration

- `init`
  - create or update the canonical doc system, especially `docs/agent-handbook.md`, `docs/engineering-workflow.md`, `docs/testing-strategy.md`, and `docs/documentation-standards.md`
- `feature-workflow`
  - plan and deliver documentation updates as part of the change
  - the final diff must include relevant documentation changes
- `bug-workflow`
  - identify which troubleshooting, operator, API, or user-facing docs changed because of the fix, then update them before completion
- `atualizar-docs`
  - this skill is for PR-level scope: which docs must change because of THIS feature or bug. For repo-wide audit, drift detection across all `.md` files, optimization passes, and on-demand maintenance, use the `atualizar-docs` skill instead. Do not duplicate that scope here.

## Knowledge Graph as Documentation Cross-Check (optional)

Se o projeto tem `code-review-graph` configurado (`.code-review-graph/graph.db` E binário no `$PATH`, OU MCP server `mcp__code-review-graph__*`), use-o ANTES de decidir quais docs precisam mudar.

**Detecção:**

1. MCP? `mcp__code-review-graph__detect_changes_tool` / `mcp__code-review-graph__get_affected_flows` / `mcp__code-review-graph__list_communities`.
2. CLI? `code-review-graph detect-changes --base BASE_SHA` + `code-review-graph wiki`.
3. Nenhum: prosseguir com mapeamento manual (fallback gracioso).

**O que cruzar:**

- `affected_flows` do diff atual — cada flow tocado provavelmente tem documentação em `docs/architecture/*`, runbook, ou API reference. Inclua esses surfaces na lista de canonical docs a atualizar.
- `list_communities` ou `wiki` — module/community presente no grafo mas sem entrada nos docs canônicos vira **documentation gap** a reportar no output contract.
- `changed_functions` com `is_public=true` — funções públicas novas/modificadas devem aparecer em `docs/api-reference.md` ou equivalente. Cruze com presença no doc.

O grafo dá objetividade ao "quais docs precisam mudar" em vez de depender só de intuição sobre o diff.

## Output Contract

Always return:

- canonical docs touched
- documentation source of truth
- required updates
- evidence checked against repository reality
- remaining documentation gaps

## References

- [Doc System](references/doc-system.md)
