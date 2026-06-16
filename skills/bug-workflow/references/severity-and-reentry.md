# Severity and Reentry

## Severity

Use this quick classification during triage (same table as SKILL.md Stage 1b):

| Severidade | Sintoma | Postmortem | Communication | SLA fix |
|------------|---------|------------|---------------|---------|
| `critica` | Crash, data loss, security issue, full outage, broken production revenue path, P0 paging | Obrigatório | Obrigatória, < 15min primeiro update | < 4h |
| `alta` | Core functionality broken, no acceptable workaround, P1 | Obrigatório | Obrigatória, < 1h primeiro update | < 24h |
| `media` | Functional bug with workaround or limited blast radius, P2 | Opcional | Não obrigatória | < 1 semana |
| `baixa` | Cosmetic issue, narrow edge case, backlog candidate, P3 | Não | Não | Best-effort |

Severity changes urgency and triggers the conditional arms (Stage 5b Postmortem, Stage 5c Communication), not the gate order. Detective still runs before Bug Fixer.

## Core Flow Detection

Treat a bug as `core` when it touches:

- authentication, session, or authorization
- payments, billing, commissions, or revenue logic
- checkout, sales conversion, or the primary money-making flow
- public unauthenticated endpoints
- user data persistence or integrity
- legally sensitive or compliance-sensitive workflows

Core bugs require the Bug Fixer to add or update a smoke test.

## Mandatory Closure Outputs

For any code-changing bugfix, the final diff must include:

- relevant automated test changes
- relevant documentation changes

The workflow is not complete without both.

## Optional Hardening Lens Routing

Use these extra lenses only when the patch justifies them:

- `integration-checker`
  - route, DTO, schema, middleware, header, env/config, or cross-module wiring changed
- `local-code-review`
  - diff is broader than a tiny localized patch
- `qa-engineer`
  - bug is visibly user-facing and the fix changes important runtime behavior
- `whitebox-pentest`
  - auth, authorization, tenancy, public endpoint, upload, sensitive-data, or LLM/tool surfaces are involved
- performance check
  - the fix touches a hot endpoint, hot query, or production loop; p95 regression > 10% reenters Bug Fixer

## Reentry Rules

Use the smallest loop that preserves correctness:

- Reenter `Bug Fixer` when:
  - the root cause still looks correct
  - the regression test is fine
  - the fix is incomplete, too broad, or introduces side effects
  - preserved-behavior checks are missing or weak
  - the fix solves the reported bug by collapsing another existing behavior dimension
- Reenter `Detective` when:
  - the bug was not actually reproduced
  - the regression test does not reflect the original failure
  - new evidence contradicts the original root cause
  - multiple failed fixes suggest the wrong hypothesis

After any new fix attempt, rerun `Impact Reviewer`.

If repository test or documentation updates are added late, rerun the closure stage before completion.

## Stop Conditions

Stop the workflow and return to the user when:

- Detective cannot form a credible root-cause hypothesis
- the bug cannot be reproduced and there is not enough production evidence
- the required fix expands into a large refactor or feature effort
- a third fix attempt still fails to resolve the issue cleanly
- the workflow cannot keep role boundaries clear enough to trust the handoffs

At that point, recommend either a deeper investigation or a separate feature/refactor plan.
