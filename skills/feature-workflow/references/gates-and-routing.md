# Gates and Routing

Use this file to decide which roles and gates are required for a given feature and where to reenter when a gate fails.

## Workflow Modes

Use one of these modes:

- `discovery-only`
  - product framing without implementation
- `lean-delivery`
  - localized, low-risk implementation path
- `robust-delivery`
  - full gated path for larger or riskier features
- `review-rerun`
  - rerun late gates on existing implementation
- `spike`
  - time-boxed experiment, knowledge deliverable, no delivery gates, code never merged
- `refactor` (route, combinable with lean/robust)
  - no Gate 0, characterization tests before moving code, no behavior change allowed

## Default Gate Order

1. Intake and feature dossier
2. Product Review
3. Research, when needed
4. Planning
5. Plan Critic
6. User approval for substantial work
7. Implementation
8. Test Engineer (automated tests)
9. Review Council
10. Integration Checker
11. Security, concurrency, and FinOps lenses, when triggered
12. Functional QA, Design Audit, and Accessibility, when triggered
13. Final Validator
14. Closure Stage for repository test and documentation updates

Do not skip from planning straight to “done”.

## Lean vs Robust Routing

Use `lean-delivery` when all are true:
- change is localized
- architecture is already obvious from the codebase
- no core flow changes
- no security-sensitive or compliance-sensitive surface changes
- no broad contract or shared-type churn

Use `robust-delivery` when any are true:
- feature spans multiple layers or modules
- it touches auth, revenue, public intake, or legally sensitive flows
- rollout or migration risk is meaningful
- there are real architecture alternatives to compare
- concurrency, performance, or security risk needs dedicated scrutiny

In `lean-delivery`:
- Research is optional and often skipped
- Implementation may be one slice instead of several
- Final Validator may be skipped only under the strict conditions defined in `SKILL.md`

In `robust-delivery`:
- keep the full gate chain unless the user explicitly narrows scope

## Worktree Policy

For any code-changing run, prefer a dedicated git worktree.

Use the current workspace directly only when:
- the user explicitly asks for it, or
- the current checkout is already an isolated worktree or otherwise intentionally dedicated to the task

For parallel implementation:
- one dedicated feature worktree is acceptable when ownership is cleanly separated
- separate worktrees per implementer are better when merge or coordination risk is high

## When Research Is Required

Run Researcher when any of these are true:
- the feature depends on a new library, SDK, or API
- there are two or more plausible architecture shapes
- the feature touches security, compliance, or sensitive data flows
- the feature has real performance or scaling risk
- the codebase alone does not answer the design question confidently

Skip research when the work is a straightforward extension of existing patterns.

## When Each Implementer Is Needed

- Backend Implementer:
  - API, service, domain logic, background jobs, permissions, or persistence behavior changes
- Frontend Implementer:
  - UI, page flow, interaction states, client validation, or presentation logic changes
- DBA:
  - schema, migration, index, data backfill, or query-shape changes

Do not launch an implementer if the plan does not require that slice.

## Parallel Implementation Rules

- Maximum three implementation tracks at once.
- Each worker must have explicit ownership.
- Prefer:
  - backend + frontend in parallel when the interface contract is already clear
  - DBA before backend when the backend change depends on a migration
  - frontend after backend when the API shape is still unsettled

## Test Depth Routing

Use `testing-strategy` when it exists to choose the family-specific suite mix.

Use the lightest test mix that still proves the feature safely:

- Small internal enhancement:
  - focused unit or integration tests
- API or workflow change:
  - targeted integration tests plus nearby regression checks
- UI or user flow change:
  - component or integration coverage plus targeted E2E
- Core flow change:
  - smoke coverage required or existing smoke path updated

Treat these as core-flow changes:
- auth, authorization, session handling
- payments, billing, commissions, or revenue paths
- checkout, proposal, sales conversion, or public intake flows
- user-data integrity, legal flows, or compliance-sensitive actions

## Review Routing

Add deeper scrutiny when relevant:

- Integration review:
  - shared interfaces, contract changes, cross-module wiring
- Security review:
  - auth, sessions, uploads, secrets, public endpoints, webhooks, AI actions, sensitive data
- Design review:
  - visually meaningful UI work, responsive layout changes, onboarding, sales-critical UX
- Performance or concurrency review:
  - background jobs, queues, locking, hot queries, fan-out work, large list rendering
  - for meaningful concurrency risk, dispatch the `concurrency-analyst` subagent as a dedicated lens (step 11c); performance baseline is Gate 5

The Review Council may incorporate these checks directly or call them out explicitly in the review handoff.

Run `Integration Checker` as its own gate when any of these are true:
- backend and frontend both changed
- routes, schemas, DTOs, or shared types changed
- auth, middleware, tenant resolution, or public endpoint behavior changed
- env vars or runtime configuration changed
- a refactor moved modules, imports, or ownership boundaries

Even when none of the above are true, use it for medium or large diffs when cross-module breakage is plausible.

## Documentation Routing

Use `agent-docs` when it exists to identify the canonical documentation that must change.

Update canonical docs when the feature changes:

- user-visible behavior
- setup, environment, or local commands
- workflow or review rules
- APIs, schemas, events, or shared contracts
- operator, support, runbook, or troubleshooting knowledge
- architecture or durable decisions

For any code-changing feature, the final diff must include relevant documentation changes.

## Reentry Rules

Return to the smallest stage that preserves correctness:

- Reenter Product Review when:
  - the requested scope does not solve the actual problem
  - success criteria are still unclear
- Reenter Research when:
  - a later gate exposes a missing architecture comparison
  - a new external dependency or constraint appears
- Reenter Planning when:
  - the task split is wrong
  - the rollout or test strategy is insufficient
  - the approved plan and implementation diverged materially
- Reenter Implementation when:
  - review or tests reveal concrete code issues
  - the root plan is still sound
- Reenter Test Engineer when:
  - tests were expanded or corrected
  - a failed validation depends on re-running evidence
- Reenter Review Council when:
  - code changed after a blocking review
- Reenter Integration Checker when:
  - code changed after a blocking integration verdict
  - routes, types, or consumers were rewired after review
- Reenter Functional QA when:
  - code changed after a blocking QA, design-audit, or accessibility verdict
- Reenter Final Validator when:
  - any implementation, test, review, or integration update happened after a previous validator rejection
- Reenter Closure Stage when:
  - repository test or documentation updates were added after a previous late-gate pass
  - the final diff did not yet satisfy the mandatory test-update and doc-update rules

## Stop Conditions

Stop and return to the user instead of forcing the pipeline when:
- Product Review rejects the feature direction
- the plan implies a large architecture program instead of a scoped feature
- the feature cannot be safely split into owned slices
- required external information is missing and no reasonable assumption is safe
- a third implementation loop still fails to satisfy tests or review

At that point, recommend either a narrower feature or a separate architecture initiative.
