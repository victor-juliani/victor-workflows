---
name: app-xray
description: Use when the user wants a full application audit or x-ray — hunting bugs, broken functionality, missing business rules, and security issues across an ENTIRE app (website, desktop, API, CLI, MCP server), not a single feature or diff. Triggers: "full analysis", "x-ray da aplicação", "audit the whole app", "find everything broken", "health check completo", "varredura completa". NOT for a single known bug (/bug), one feature's QA (qa-engineer), a diff (local-code-review), security-only (whitebox-pentest), or pre-launch robustness only (production-readiness). Invoking `app-xray` is explicit permission to use subagents for the defined lenses.
user-invocable: true
---

# App X-Ray

Full-application audit orchestrator. Runs structured lenses over an entire app to find: confirmed bugs, broken functionality, missing business rules, security vulnerabilities, and concurrency/resilience risks.

**The x-ray is READ-ONLY. It finds and routes — it never fixes.** Every confirmed defect routes to `/bug`; every missing capability routes to `/discovery` or `/feature`; residual risks go to a backlog list.

Keep the main agent as the orchestrator. Launch subagents via the `Agent` tool for the lenses. If a lens cannot be delegated, emulate it sequentially and keep the same gates.

## When NOT to Use (boundaries)

| You actually want | Use instead |
|---|---|
| Fix one known bug | `/bug` (bug-workflow) |
| QA of one feature/page | `qa-engineer` |
| Review a diff/branch | `local-code-review` |
| Security audit only | `whitebox-pentest` / `blackbox-pentest` |
| Pre-launch robustness only (arch/concurrency/resilience/security) | `production-readiness` |
| Conventions/standards map | `padronizacao-de-codigo` |

`app-xray` is the superset: it includes those lenses where they apply and adds the two no other skill covers — business-rule gap analysis and the whole-codebase bug sweep.

## Knowledge Graph — REQUIRED When Available

Detection, in order: (1) `mcp__code-review-graph__*` tools in scope → use native tool calls; (2) `test -f .code-review-graph/graph.db && command -v code-review-graph` → use CLI; (3) neither → skip with graceful fallback.

**If the graph is available, it is REQUIRED input for Phases 1–3 — not optional.** Skipping an available graph must be justified in the report's Coverage Statement. Per phase:

- **Phase 1 (Map):** `get_architecture_overview` / `wiki` + `list_communities` + affected flows → feature inventory and entry points without grepping blind.
- **Phase 2 (Business Rules):** `semantic_search_nodes` on domain keywords (pay, refund, role, limit, quota, approve…); `callers_of` on critical mutations to find unguarded paths; flows lacking guard nodes.
- **Phase 3 (Bug Sweep):** `list_communities` to partition the codebase across finders; `test_gaps` to prioritize untested high-risk functions; `risk_score` to rank.
- **Phase 6 (Report):** remaining `test_gaps` feed the coverage statement.

Graceful fallback: no graph → partition by directory, map via feature-mapper alone. Never fail for lack of graph.

## Modes

- **`lite`** — small app (≲10k LOC) or quick check: Phases 0, 1, 3 (one round, 3 angles), 4-lite (whitebox-pentest only if sensitive surfaces exist), 6.
- **`full`** — default for real products: all phases, loop-until-dry sweep, production-readiness delegation, runtime QA.

## Workflow

### Phase 0 — Scope & Access

- If the user already stated target, access, and depth, do NOT re-interview. Otherwise ask once (max 4 questions): target path/URL; access (code only / running instance only / both); depth (lite/full); known pain areas or off-limits zones.
- Detect: stack family (reuse `testing-strategy` classification), UI presence, running instance, graph availability (per above).
- Output: `XRAY DOSSIER` per [report template](references/report-template.md).

### Phase 1 — Map

- Launch the `feature-mapper` agent (graph-first per its Fase 1.5) to produce: feature inventory, critical flows ranked by business impact, entry points, external dependencies, state-mutation points.
- Every later lens consumes this map — do not let lenses re-derive the app from scratch.

### Phase 2 — Business-Rule Gap Analysis

- Launch the Business-Rule Gap Analyst with the prompt from [role prompts](references/role-prompts.md).
- Method is mandatory, in this order:
  1. **Rule inventory** — extract declared/implied rules from: docs/specs/README, validation schemas, DB constraints, test assertions, issue tracker, UI copy.
  2. **Expected-rule checklist per critical flow** — for each flow from the map ask: authorization on every state transition? server-side validation mirroring client-side? money/quantity invariants? idempotency on retries? limits/quotas? audit trail where compliance demands?
  3. **Enforcement check** — for each expected rule, find the enforcement point or record **evidence of absence** (the file:line where it should be and isn't).
- Reading the code is not enough: absence does not show up by reading what exists. The checklist forces the negative space.
- Output: `MISSING-RULE` findings.

### Phase 3 — Bug Sweep (whole codebase)

- Partition the codebase (graph communities, else directories). Dispatch parallel finders, each with ONE angle from [role prompts](references/role-prompts.md): error handling, null/boundary, async/race, resource lifecycle, state machines, dead/unreachable paths.
- **Loop until dry:** rerun finders with fresh angles/partitions until 2 consecutive rounds produce nothing new (lite mode: single round). Deduplicate against ALL seen findings, not only confirmed ones.
- **Adversarial verification is mandatory:** every finding goes to a SEPARATE verifier subagent prompted to REFUTE it. Only findings that survive become reportable. Findings that can't be confirmed are labeled `INCONCLUSIVE` and can never be CRITICAL/HIGH.
- Max 3 finder subagents in parallel.

### Phase 4 — Deep Lenses

- **Full mode:** invoke `production-readiness` (covers architecture, concurrency, resilience, security via whitebox/blackbox-pentest). Feed it the Phase 1 map so it skips its own discovery.
- **Lite mode:** invoke `whitebox-pentest` only if the map shows sensitive surfaces (auth, payments, uploads, public endpoints, LLM); add a `concurrency-analyst` spot-check only on shared write-points flagged in Phase 3.
- Security findings HIGH/CRITICAL pass through `whitebox-pentest`'s inline TP/FP triage (§3.3) before counting — only TRUE POSITIVE findings are reportable.

### Phase 5 — Runtime QA (conditional: running instance available)

- `qa-engineer` on the top flows from the map (happy path + key edge states). If no running instance and one is cheap to start, ask once; otherwise record the skip in the Coverage Statement.
- `frontend-auditor` if the app has meaningful UI (reads `docs/DESIGN.md` when present).

### Phase 6 — Consolidated Report

- Deduplicate across lenses (same defect found by sweep and pentest = one finding, highest-severity classification).
- Severity rubric (mandatory, no improvisation):
  - **CRITICAL** — exploitable security TRUE POSITIVE (CVSS ≥ 7.0), data loss/corruption, money-path defect, crash on core flow.
  - **HIGH** — core functionality broken without workaround; missing business rule on sensitive flow (authz/validation/money); confirmed race on shared write-path.
  - **MEDIUM** — non-core defect with workaround; missing rule on non-sensitive flow; resilience gap.
  - **LOW** — edge case, hygiene, polish.
- Route every finding: confirmed defect → `/bug`; missing capability/rule → `/discovery` or `/feature`; residual risk → backlog.
- **Coverage Statement is mandatory:** what was NOT covered (skipped lenses, unswept partitions, INCONCLUSIVE findings, graph unavailable/unused and why). Silent truncation reads as "covered everything" — forbidden.
- Output: `XRAY REPORT` per [report template](references/report-template.md). Persist to `docs/audits/xray-YYYY-MM-DD.md` on request.

## Orchestration Rules

- Read-only: no role edits production code. Found something trivially fixable? Route it — fixing mid-x-ray breaks evidence and scope.
- **Dedup against prior audits:** if `docs/audits/` or a previous production-readiness/x-ray report exists, re-verify those findings at current HEAD instead of re-reporting them — mark each as still-open / fixed / regressed.
- **Full-mode checkpoint:** after Phase 3, present interim findings and confirm before launching the deep lenses (Phase 4 is expensive). Skip the pause when the user asked for end-to-end autonomous execution.
- Anti-fabrication: every finding needs file:line evidence plus a concrete failure scenario (bugs) or evidence of absence (missing rules). No invented metrics, no "potential issue" without a path to confirm or refute.
- Use `TodoWrite` to track each phase.
- Stop conditions: target too large for one pass → propose splitting by community/module and x-ray the highest-risk slice first; no code AND no running instance → only `blackbox-pentest` plus doc analysis are possible — say so and downscope.

## Rationalizations to Reject

| Excuse | Reality |
|---|---|
| "Grep and tree are enough to map the app" | If a graph exists, it gives flows/communities/test-gaps grep cannot. Required when available. |
| "Business rules will surface while reading the code" | Absence is invisible in what exists. Run the expected-rule checklist. |
| "The finder was confident, no need to verify" | Unverified = INCONCLUSIVE. Every reported bug survived a refuter. |
| "One sweep round found plenty, that's thorough enough" | Dryness criterion is 2 empty rounds (full mode). Volume ≠ coverage. |
| "I'll just fix this small one while I'm here" | X-ray is read-only. Route to `/bug`. |
| "Report everything found to look comprehensive" | Noise buries the CRITICALs. Verified findings + honest Coverage Statement. |

## Red Flags — STOP

- About to edit a file → x-ray is read-only.
- A reported bug has no file:line + failure scenario → it is not reportable yet.
- Sweep declared done after one round in full mode → run the dryness loop.
- Report has no Coverage Statement → incomplete.
- Graph available but unused with no justification → Phase 1 violation.

## References

- [Role Prompts](references/role-prompts.md)
- [Report Template](references/report-template.md)
