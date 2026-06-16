# Stack Family Matrix

Use this matrix to choose a modern default test portfolio by stack family.

## Shared Baseline

Apply these rules across all families:

- risk-based depth instead of equal coverage everywhere
- deterministic execution and fixtures
- contract checks at boundaries
- narrow smoke or E2E surface for critical flows
- fresh command evidence before claiming success

## Web Frontend

Default model:
- testing-trophy shape
- user-centric component and integration tests first
- small E2E surface for critical journeys

Required suites:
- component or integration tests for interactive behavior
- accessibility checks for meaningful UI
- smoke or targeted E2E for core journeys
- API contract coverage when the frontend depends on typed or structured payloads

Avoid:
- large snapshot-only suites
- broad mock-only coverage that skips real states

## Backend API or Services

Default model:
- integration-first
- domain invariants protected close to the business logic
- contract tests at service boundaries

Required suites:
- unit tests for pure domain logic
- integration tests with real or ephemeral persistence
- contract tests for API, events, jobs, or shared schemas
- smoke coverage for revenue, auth, or other core paths

Strong additions when risk is high:
- property-based tests
- concurrency or idempotency checks

## Full-Stack Monolith or BFF

Default model:
- vertical-slice testing
- fewer duplicated assertions across layers

Required suites:
- route or use-case integration tests across the real stack slice
- component or page tests for important UI state
- smoke or E2E for the most critical user flows

Avoid:
- restating the same behavior separately in controller, service, and UI tests unless each layer has a distinct risk

## Mobile

Default model:
- integration-first on emulator or device
- targeted UI automation for high-value flows

Required suites:
- app-layer integration tests
- flow-level UI tests
- minimal device or viewport matrix for supported targets
- network contract checks when the app depends on structured responses

## Libraries and SDKs

Default model:
- public-API contract focus
- compatibility awareness

Required suites:
- public API regression tests
- compatibility matrix for supported runtimes or versions
- executable examples or fixtures
- property-based or fuzz tests where parsing or transformation risk is meaningful

## Data Pipelines and ETL

Default model:
- data contract enforcement
- golden datasets
- restart and idempotency safety

Required suites:
- schema and data contract validation
- deterministic dataset-based regression tests
- idempotency and replay checks
- backfill or resume-path checks for operationally important jobs

## LLM and Agent Systems

Default model:
- eval-driven regression
- structured contract checks around tools and orchestrators

Required suites:
- orchestrator and adapter tests
- tool schema and prompt-shape validation
- golden scenarios or eval sets
- safety, policy, cost, or latency regression checks where they matter

Avoid:
- treating a single happy-path prompt as enough coverage

## Change Routing

Escalate suite depth when the change touches:

- auth, authorization, session, or identity
- money movement, billing, or revenue
- user-data integrity or destructive actions
- public endpoints, webhooks, or uploads
- shared contracts, schemas, or tool interfaces
- concurrency, queues, or retries

For these changes, smoke coverage is expected and contract gaps are blocking.
