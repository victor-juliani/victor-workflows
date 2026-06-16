---
name: testing-strategy
description: Use when defining, auditing, or updating the automated test strategy for a repository or code change, especially when the right coverage model depends on stack family, risk, and workflow stage.
---

# Test Strategy

Choose the lightest automated suite mix that still proves the change safely. Start from stack family, then tighten based on real risk.

## Non-Negotiables

- Every code-changing feature or bug must leave the repository with relevant automated test file changes.
- Prefer deterministic tests. Control time, random, network, queues, and fixtures.
- Prefer real or ephemeral infrastructure at system boundaries over mock-heavy false confidence.
- Keep end-to-end coverage narrow and focused on critical paths.
- Protect contracts, invariants, and regressions with automation, not only manual QA.
- Use real repository commands and real file paths in the strategy.

## Quick Start

1. Classify the repository or slice using the stack family table below (full reference in [`references/stack-family-matrix.md`](references/stack-family-matrix.md)).
2. Mark the change risk profile (table below).
3. Apply the Minimum Viable Strategy formula.
4. Name the exact files, commands, smoke expectations, and fixtures that must change.
5. If the current change does not update repository tests, block completion and say what is missing.

## Stack Family Quick Reference

| Family | Trigger signals | Default test shape | Required suites |
|--------|-----------------|--------------------|-----------------|
| **Web Frontend** | React/Vue/Svelte/Angular/SolidJS components; TSX/JSX; CSS-in-JS | Testing Trophy (component > integration > E2E) | component or integration tests; a11y for meaningful UI; narrow E2E for core journeys; API contract |
| **Backend API/Services** | FastAPI/Express/Spring/Rails routes; service layer; ORM | Integration-first | unit (pure domain); integration with real or ephemeral DB; contract at boundaries; smoke for revenue/auth |
| **Full-Stack Monolith/BFF** | Next.js routes + DB; Rails/Django + ERB/templates | Vertical slice | route or use-case integration; component for important UI state; smoke for critical flows |
| **Mobile** | iOS/Android native; React Native/Flutter | Integration-first on emulator | app-layer integration; flow-level UI; minimal device matrix; network contract |
| **Libraries/SDKs** | Published package, no application surface | Public-API contract focus | API regression; compatibility matrix; executable examples; property-based for parsing/transform |
| **Data Pipelines/ETL** | DAGs, batch jobs, dbt models, Spark/Beam | Data contract enforcement | schema validation; deterministic dataset regression; idempotency/replay; backfill check |
| **LLM/Agent Systems** | Prompts, tool schemas, orchestrators, RAG | Eval-driven regression | orchestrator/adapter tests; tool schema validation; golden scenarios; safety/cost/latency where they matter |

## Risk Profile

Mark the change against this list. Multiple risks compound — apply each that applies.

| Risk | Trigger | Suite escalation |
|------|---------|------------------|
| **Core flow** | Touches the main user journey or revenue path | Add narrow E2E or smoke |
| **Boundary contract** | Public API, webhook, event schema, library export | Add or update contract tests |
| **Auth/identity** | Login, session, RBAC, token issuance | Add explicit auth integration test + negative cases |
| **Data integrity** | Migrations, destructive ops, money movement | Add invariant test + property-based where applicable |
| **UI state** | Forms, async UI, accessibility-critical | Add component test covering loading/error/empty states |
| **Performance** | Hot path, batch job, query under load | Add benchmark or budget assertion |
| **Concurrency** | Queues, retries, parallel writes | Add idempotency test + race condition scenario |

**Rule of compounding:** if 2+ risks apply, do not also drop existing suites — add layers. The lightest model wins **at equal risk**, not at higher risk.

## Minimum Viable Strategy Formula

For a given change:

```
required_suites = base_suites_for_family
                + escalations_from_each_risk
                - duplicates(across_layers)
```

Where:
- `base_suites_for_family` comes from the stack family table
- `escalations_from_each_risk` comes from the risk profile table
- `duplicates(across_layers)` removes the same behavior asserted in controller + service + UI when only one layer carries the actual risk

The output is the **lightest** suite that still covers the change. If the diff does not touch a layer, do not require tests on that layer just to feel thorough.

## Examples

**Frontend change — adding a "Save Draft" button to a form**
- Family: Web Frontend → component test
- Risk: UI state (loading/error/empty) → expand component test to cover those
- Result: 1 component test file updated; no E2E needed because no critical journey changed

**Backend change — adding a `/refunds` endpoint**
- Family: Backend API → unit + integration + contract
- Risks: core flow, boundary contract, money movement, auth → add E2E smoke + auth negative case + invariant test on idempotency
- Result: integration test (real DB), contract test, smoke E2E, auth negative cases, idempotency property test

**LLM change — adding a new tool to an agent**
- Family: LLM/Agent → orchestrator + tool schema + golden scenarios
- Risk: boundary contract → tool schema must be tested
- Result: schema validation test + 2-3 golden scenarios exercising the new tool

**Data pipeline change — fixing a backfill bug**
- Family: Data Pipelines → idempotency/replay + dataset regression
- Risk: data integrity → invariant test for the affected metric
- Result: regression test on a golden dataset reproducing the bug + idempotency assertion

## Knowledge Graph as a Test-Gap Source (optional, recomendado)

Se o projeto tem `code-review-graph` configurado (`.code-review-graph/graph.db` E binário no `$PATH`, OU MCP server `mcp__code-review-graph__*`), o grafo já reporta funções sem cobertura. Use-o em Closure stage e durante planejamento de testes:

**Detecção:**

1. MCP? `mcp__code-review-graph__detect_changes_tool` / `mcp__code-review-graph__query_graph` com `pattern=tests_for`.
2. CLI? `code-review-graph detect-changes --base BASE_SHA | jq '.test_gaps'`.
3. Nenhum: pular esta seção (fallback gracioso — voltar à inspeção manual da diff).

**O que extrair:**

- `test_gaps` — lista determinística de funções modificadas sem cobertura de teste. Cruze cada item com a stack family para decidir se o gap é aceitável (utility puro com semântica óbvia) ou bloqueante (handler com side effect, money path, auth, data integrity).
- `query_graph pattern=tests_for` para qualquer função suspeita — confirma se há teste antes de aceitar fechamento. Substitui Grep manual por `describe` / `test`.

Use no Closure stage como **checklist objetivo** antes de declarar "tests updated". Sem grafo, a checagem permanece via varredura manual do diff.

## When to escalate beyond this skill

- Concurrency risk surfaced and not fully covered by an idempotency test → invoke `concurrency-analyst`
- Auth or money risk on a path that crosses multiple services → invoke `whitebox-pentest`
- Resilience risk (timeouts, retries, cascades) → invoke `chaos-engineer`

## Workflow Integration

- `init`
  - create or update `docs/testing-strategy.md` with stack family, default suites, commands, fixtures, and smoke policy
- `feature-workflow`
  - use this skill in planning, implementation, and closure
  - the final diff must include relevant automated test changes
- `bug-workflow`
  - use this skill for regression-test-first discipline and for deciding which nearby suites or smoke paths must also change

## Output Contract

Always return:

- stack family
- risk profile
- required suites
- repository-local commands
- mandatory test file updates
- remaining gaps or blockers

## References

- [Stack Family Matrix](references/stack-family-matrix.md)
