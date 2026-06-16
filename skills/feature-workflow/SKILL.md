---
name: feature-workflow
description: Orchestrate feature delivery through product review, planning, implementation, testing, review, integration checking, and validation. Use when the user wants a new feature, substantial enhancement, or scoped refactor delivered with risk-based gates from lightweight delivery to robust multi-role execution. Invoking `feature-workflow` is explicit permission to use subagents for these roles.
user-invocable: true
---

# Feature Workflow

Run feature work as a gated delivery pipeline instead of jumping straight into code.

Keep the main agent as the orchestrator. Launch subagents via the `Agent` tool for the defined roles. If a role cannot be delegated, emulate it sequentially in the orchestrator and preserve the same gates.

This workflow uses a gated delivery shape:
- preserve product and planning gates before implementation
- keep implementation split by ownership when useful
- require explicit test and review passes before calling the feature done
- require the final diff for any code-changing run to include relevant automated test changes and relevant documentation changes
- require a final closure stage for project automated tests and existing documentation after the implementation path is stable
- use markdown handoffs embedded in the conversation instead of long-lived canvas agents

## Helper Skills Used

These helper skills are available locally and should be invoked when their lens applies:
- `product-review`
- `architect-review`
- `plan-critic`
- `frontend-design`
- `qa-engineer`
- `frontend-auditor`
- `local-code-review`
- `padronizacao-de-codigo`
- `whitebox-pentest`
- `design-discovery`
- `testing-strategy`
- `agent-docs`
- `superpowers:brainstorming`
- `superpowers:writing-plans`
- `superpowers:test-driven-development`
- `superpowers:using-git-worktrees`
- `superpowers:verification-before-completion`
- `superpowers:dispatching-parallel-agents`
- `superpowers:finishing-a-development-branch`

Invoke `integration-checker` and `concurrency-analyst` via the `Agent` tool (subagents, not skills).

## Knowledge Graph (opcional, recomendado quando disponível)

Se o repositório tem `code-review-graph` configurado (`.code-review-graph/graph.db` E daemon rodando OU MCP server em `.mcp.json`), as etapas abaixo consomem o grafo para transformar análise discursiva em fato estrutural:

- **Gate 0b (Architecture Review):** opcionalmente alimentar com `code-review-graph wiki` para mapa de communities/flows existentes.
- **Gate 2 (Review Council):** `local-code-review` já consome o grafo no Step 1.5 (risk_score, test gaps, affected flows).
- **Step 10 (Integration Checker):** passar `GRAPH_AFFECTED_FLOWS` como input explícito quando capturado por `local-code-review`.
- **Step 13 (Final Validator):** usar `code-review-graph detect-changes --base BASE_SHA` (CLI) ou `mcp__code-review-graph__detect_changes_tool` + `get_impact_radius` (MCP, para expandir consumers recursivos) como side-effect search estrutural.
- **Step 14 (Closure):** consultar test gaps do grafo para confirmar cobertura por função, não só por intuição.

Detecção e fallback gracioso seguem o mesmo padrão da `local-code-review` (Step 1.5). Se o grafo não estiver disponível, todas as etapas seguem funcionais — só perdem precisão estrutural.

## Subagent Mapping

Dispatch the roles via the `Agent` tool with the right subagent_type:

| Role kind | subagent_type | Notes |
|-----------|---------------|-------|
| Analysis / review (read-only) | `Explore`, `Plan`, or `general-purpose` | Read-only reasoning |
| Implementation | `general-purpose` | May edit files |

Always use `TodoWrite` to track each gate as a task so progress is visible.

## Modes

Route the workflow to the lightest mode that still preserves confidence:

- `discovery-only`
  - clarify the problem, run Product Review, and stop before implementation
- `lean-delivery`
  - for localized, low-risk features or scoped enhancements
- `robust-delivery`
  - default for substantial, cross-module, or business-critical features
- `review-rerun`
  - when implementation already exists and only the late gates need to rerun
- `spike`
  - time-boxed experiment to answer a technical question; deliverable is knowledge, not merged code
- `refactor`
  - technical restructuring with no product-visible behavior change

### Spike mode

Use when the input is a question to answer ("does approach X hold?", "can we migrate to Y?"), typically a `spike` issue from `/discovery` or an open unknown blocking a plan.

- Define up front: the question, the time-box, and the decision the answer unblocks.
- Skip Gate 0, Gate 1, and the delivery gates — a 5-line experiment plan (question, approach, evidence sought, time-box, decision criteria) replaces the full plan.
- Run the experiment in a disposable worktree. TDD and code-quality gates do not apply: spike code is throwaway by definition.
- **Hard rule: spike code is NEVER merged or promoted to production.** If the approach works, a normal feature run reimplements it with full gates.
- Output: `SPIKE` handoff (question, what was tried, answer, evidence, remaining unknowns, recommendation) from [handoff templates](references/handoff-templates.md). The findings feed back into the discovery brief or the feature plan.
- Closure (Gate 4) does not apply — there is no production diff; the findings doc is the only artifact.

### Refactor route

Use when the work is a technical refactor with no product-visible behavior change (any delivery mode can carry this route).

- Skip Gate 0 — product-review does not apply to technical refactoring (see quality-gates.md). Replace it with a short intent check: motivation, invariants to preserve, expected payoff.
- Run Gate 0b (architect-review) when the refactor is structurally significant — usually yes.
- The plan must name the preserved behavior explicitly and require characterization tests for poorly covered areas BEFORE moving code.
- Behavior changes are out of scope: if a real behavior improvement appears mid-refactor, split it into its own feature issue instead of bundling.
- Functional QA (Gate 3) is usually skipped — there is no new behavior to test; the full automated suite green before AND after the refactor is the evidence.
- All other gates (Review Council, Integration Checker, Closure) apply normally.

Prefer `lean-delivery` when all are true:
- one implementation slice or one small backend-plus-frontend change
- no major architecture uncertainty
- no auth, revenue, public endpoint, or compliance-sensitive change
- no contract or shared-type churn with broad blast radius

Prefer `robust-delivery` when any are true:
- multiple modules or layers change
- the feature changes a core flow
- the architecture is uncertain
- the rollout or migration is non-trivial
- security, concurrency, or performance risk is meaningful

## Quick Start

When the user invokes `feature-workflow`:
1. Build a compact feature dossier from the user request, spec, ticket, GitHub issue, or linked doc.
2. Decide which mode applies:
   - discovery only
   - lean delivery
   - robust delivery
   - review or validation rerun when implementation already exists
   - spike, when the input is a question to answer instead of a feature to ship
   - refactor route, when there is no product-visible behavior change
3. Read [gates and routing rules](references/gates-and-routing.md).
4. Read [role prompts](references/role-prompts.md).
5. Read [handoff templates](references/handoff-templates.md).

## Orchestration Rules

- Treat `feature-workflow` as explicit approval to dispatch subagents via the `Agent` tool for the defined roles.
- Use analysis subagents (`Explore`, `Plan`, `general-purpose`) for Product Reviewer, Researcher, Tech Lead planning, Review Council, Integration Checker, and Final Validator.
- Use implementation subagents (`general-purpose`) for Backend Implementer, Frontend Implementer, DBA, and Test Engineer.
- Keep the orchestrator responsible for user-facing summaries, gate decisions, and scope control.
- Default to `lean-delivery` for localized low-risk work and `robust-delivery` for the rest.
- For code-changing execution, prefer a dedicated git worktree before implementation starts (use `superpowers:using-git-worktrees`).
- When creating worktrees, place them under `<repo-root>/.worktrees/` inside the project (not sibling dirs outside the repo). Ensure `.gitignore` covers `.worktrees/`.
- Skip the worktree only when the user explicitly wants the current workspace, or when the current checkout is already an isolated worktree or otherwise intentionally dedicated to the feature.
- Do not start implementation before Product Review and a completed plan.
- For substantial features, pause after the plan and wait for explicit user approval before editing code.
- Use only the roles required by the feature. Not every feature needs frontend, DBA, research, security, or design audit.
- Do not run more than three implementation tracks in parallel.
- Require disjoint write ownership across parallel implementers.
- Do not let reviewers or validators silently modify production code.
- Do not let any role revert unrelated user changes.
- Use `testing-strategy` to classify the repository test model and to decide which repository tests must change.
- Use `agent-docs` to identify the canonical documentation surfaces that must change.
- Treat the normal Test Engineer pass and the final project test or documentation audit as separate gates.
- After implementation, review, integration, and validation stabilize, require a final audit of existing automated tests and existing documentation touched by the feature.
- Treat relevant repository test changes and relevant repository documentation changes as mandatory outputs for any code-changing run.
- If those mandatory test or documentation changes are still missing after the main implementation flow stabilizes, add them before completion and rerun the smallest verification set needed for fresh evidence.
- If the closing stage exposes a real implementation or scope gap, reenter the smallest earlier stage instead of masking the problem with test-only or doc-only changes.

## Workflow

### 1. Intake and Feature Dossier

- Normalize the request into a one-page feature dossier:
  - problem and motivation
  - target user or operator
  - desired behavior
  - constraints
  - out-of-scope items
  - environment, issue links, designs, or specs
- If the request references a ticket, issue, PR, or document, load it first.
- If the brief is incomplete but actionable, record assumptions explicitly.

### 2. Gate 0: Product Review

- Launch Product Reviewer with the prompt from [role prompts](references/role-prompts.md).
- Invoke the `product-review` helper skill inside that subagent's context.
- The goal is not architecture. The goal is whether the feature solves the right problem with the right scope.
- Expected output: `PRODUCT REVIEW` section inside the `PLAN` handoff template.
- If Gate 0 returns `REJECT`, stop and return the reasons instead of planning implementation.

### 2b. Gate 0b: Architecture Review (conditional)

- Disparar quando a feature é estruturalmente significativa: cross-module, novo serviço, mudança de arquitetura, migração técnica, ou feature core do produto.
- Invocar skill `architect-review`.
- Avaliar Findings rotulados (CRITICAL/WARNING/NOTE) produzidos pela skill.
- Regra de bloqueio: 1+ CRITICAL → revisar plano antes de Research/Planning; 1+ WARNING (sem CRITICAL) → endereçar antes de Gate 1; apenas NOTEs → prosseguir.
- Detalhes em `~/.claude/docs/quality-gates.md` seção "Gate 0b: Architecture Review".

### 3. Research

- Launch Researcher only when the feature includes notable uncertainty:
  - external libraries or APIs
  - major architecture trade-offs
  - performance-sensitive choices
  - security-sensitive designs
  - domain workflows the codebase does not already make obvious
- Expected output: `RESEARCH` handoff from [handoff templates](references/handoff-templates.md).
- In `lean-delivery`, skip Research unless a real unknown blocks trustworthy planning.

### 4. Planning

- Launch Tech Lead planning with the feature dossier plus research when present.
- Invoke `architect-review` when the feature is structurally significant and `padronizacao-de-codigo` to keep the plan aligned with repo conventions.
- If the feature touches UI and the project has no `docs/DESIGN.md`, recommend `design-discovery` as a pre-step of the plan (soft gate — does not block, but without declared visual intent the UI tends to be generic).
- When the plan is substantial, consider `superpowers:writing-plans` to produce a durable plan file.
- Require:
  - architecture shape
  - file ownership split
  - test plan (use `testing-strategy` to pin stack family, suites, commands, smoke policy)
  - documentation plan (use `agent-docs` to name the canonical docs that must change)
  - migration or rollout plan
  - specialist gates that will be needed later
- Expected output: `PLAN` handoff from [handoff templates](references/handoff-templates.md).

### 5. Gate 1: Plan Critic

- After the plan is produced, invoke `plan-critic` to audit the design doc for gaps, edge cases, and architectural flaws.
- If the plan exists only as an inline handoff, persist it to a file first (e.g. `.claude/feature-workflow/<case-id>/PLAN.md`) — the `plan-critic` subagent needs a readable file and re-audits need a stable target.
- Blocking rule: 1+ CRITICAL findings → return to Tech Lead planning, revise, and re-run `plan-critic` until 0 CRITICALs.
- Stop condition: after 3 audit rounds with CRITICALs remaining, stop iterating and return to the user (see `plan-critic` for details).

### 6. Approval Gate

- Present the plan to the user before implementation for any substantial feature.
- If the user explicitly asked for plan-only, stop here.
- If the user explicitly asked to skip approval, note that risk and continue.

### 7. Implementation

- Prepare or confirm the dedicated worktree before implementation begins (`superpowers:using-git-worktrees`). Place worktrees inside `<repo-root>/.worktrees/`.
- Launch only the implementation roles needed by the plan:
  - Backend Implementer
  - Frontend Implementer
  - DBA
- When two or more implementers can work independently, dispatch them in parallel using `superpowers:dispatching-parallel-agents`.
- Each implementer owns a disjoint slice, including the relevant code, test updates, and code-adjacent documentation for that slice.
- Require test-first discipline (`superpowers:test-driven-development`) where practical:
  - backend: unit or integration tests before or alongside behavior change
  - frontend: component, integration, or E2E coverage appropriate to the change
  - DBA: migration validation and impact analysis
- Merge implementation evidence into one `IMPLEMENTATION` handoff.

### 8. Test Engineer (Automated Tests)

- Launch Test Engineer after implementation is integrated.
- Scope: automated test verification only. Functional QA (`qa-engineer`) runs later as Gate 3 (step 12), after review, integration, and the conditional lenses stabilize the code.
- Require:
  - targeted tests for the feature
  - nearby regression checks
  - full-suite or representative-suite judgment based on feature scope
  - edge cases and state coverage
  - confirmation that the final diff includes repository test changes relevant to the feature (cross-check against `testing-strategy`)
- If a core flow changed, require smoke coverage or an update to existing smoke paths.
- Expected output: `TESTS` handoff from [handoff templates](references/handoff-templates.md).

### 9. Review Council (Gate 2: `local-code-review`)

- Launch Review Council after tests pass.
- Invoke `local-code-review` inside the council's context.
- Require diff review, plan alignment, and implementation risk review.
- Expected output: `REVIEW` handoff from [handoff templates](references/handoff-templates.md).
- If the council returns blocking findings, route back to the smallest implementation slice that can fix them.

### 10. Integration Checker (Gate 2b)

- Launch the `integration-checker` subagent via the `Agent` tool after Review Council passes.
- Require explicit wiring validation:
  - export/import chains
  - route consumption and method alignment
  - middleware, auth, and tenancy coverage
  - env vars and runtime config
  - request/response or schema contract compatibility
  - end-to-end flow connectivity
- **Knowledge graph input (se disponível):** se `local-code-review` capturou `GRAPH_AFFECTED_FLOWS` no Step 1.5, repassar essa lista como input explícito ao `integration-checker` — ele deve priorizar validação dessas rotas/handlers/jobs em vez de varrer todos os pontos de wiring.
- Expected output: integration section inside the `REVIEW` handoff from [handoff templates](references/handoff-templates.md).
- If the integration check returns blocking findings, route back to the smallest implementation slice that can fix them.

### 11. Security Lens (Gate 2c, conditional)

- If the feature touches auth, sessions, uploads, secrets, public endpoints, webhooks, AI actions, or sensitive data, invoke `whitebox-pentest` after Integration Checker.
- Pre-block (false-positive triage): every HIGH/CRITICAL finding is validated by `whitebox-pentest`'s inline TP/FP triage (§3.3: claim restatement → data-flow trace → exploitability proof → verdict) before the blocking rule applies — only TRUE POSITIVE findings count toward the gate; FALSE POSITIVEs are documented and excluded.
- Blocking rule: TRUE POSITIVE vulnerabilities with CVSS ≥ 7.0 → fix before proceeding.

### 11b. FinOps Lens (conditional)

- Disparar em mudanças de infra que afetam custo: novo cron, fila, storage persistente, escala horizontal, modelo LLM (provedor/tier), função sandboxed contínua.
- Estimar impacto de custo mensal (baseline + delta) usando preçário do provedor.
- Recomendar otimizações antes de promoção a prod (bid type, retention policy, cache layer, downgrade de modelo, batch processing).
- Sem regra de bloqueio dura — gera nota explícita para o user decidir, registrada no handoff de revisão.
- Quando skill `finops-engineer` (Phase 4.2 da roadmap) existir, usar como executora dedicada.

### 11c. Concurrency Lens (conditional)

- Disparar quando o plano marcou "Performance or concurrency review required" OU a feature toca escrita concorrente, filas, background jobs, locking, cache compartilhado, ou fluxo de pagamento.
- Despachar o agente `concurrency-analyst` via `Agent` tool com o diff e os write-points relevantes.
- Com knowledge graph disponível, alimentar com `callers_of`/`callees_of` dos write-points para mapear quem dispara cada escrita.
- Regra de bloqueio: race condition ou deadlock CRITICAL confirmado → corrigir antes do QA funcional; WARNINGs → registrar no handoff de `REVIEW` e decidir com o usuário.

### 12. Functional QA (Gate 3, conditional)

- Disparar quando a feature tem interface ou endpoints interativos, após Review Council, Integration Checker e lentes condicionais estabilizarem o código.
- Invoke the `qa-engineer` helper skill (inside the subagent's context when delegated).
- Testar fluxos reais da feature: happy path, validação, estados, navegação, edge cases; computar health score.
- Blocking rule: score ≥ 8.0 → proceed; 6.5-7.9 → fix critical bugs and retest; < 6.5 (D/F) → BLOCK.
- Expected output: functional QA section appended to the `TESTS` handoff from [handoff templates](references/handoff-templates.md).

### 12b. Design Audit (Gate 3b, conditional)

- If the feature includes visually meaningful UI, run `frontend-auditor` alongside Functional QA.
- Blocking rule: grade D/F → revise before completion.

### 12c. Gate 3c: Accessibility (conditional)

- Disparar em features com UI significativa, junto com ou logo após Gate 3 (Functional QA) e Gate 3b (Design Audit).
- Como (fallback enquanto `a11y-auditor` skill não existe — Phase 4.4 da roadmap): invocar `frontend-auditor` e filtrar resultado para a categoria a11y específica.
- Como (após Phase 4.4): invocar skill dedicada `a11y-auditor` para auditoria WCAG AA/AAA.
- Regra de bloqueio: nota a11y ≥ B → prosseguir; C → ajustes recomendados, prosseguir se user aprovar; D/F → BLOQUEAR — corrigir antes de release.
- Detalhes em `~/.claude/docs/quality-gates.md` seção "Gate 3c: Accessibility".

### 13. Final Validator

- Launch Final Validator after all applicable gates pass.
- Require:
  - impact analysis
  - gap analysis
  - side-effect search
  - invalidated-test search
  - verdict: `APPROVE` or `REJECT`
- **Knowledge graph (recomendado, se disponível):** ANTES de fazer side-effect search discursiva, rodar `mcp__code-review-graph__detect_changes_tool` (ou CLI `code-review-graph detect-changes --base BASE_SHA`; expandir consumers recursivos via `get_impact_radius` quando o MCP estiver disponível) para obter:
  - lista determinística de consumers downstream das funções modificadas (`callers` recursivos)
  - flows/rotas afetados que NÃO foram revisados pelos gates anteriores
  - test gaps remanescentes após Closure
  - risk_score final do diff
  Usar essa lista como CHECKLIST de side-effects a inspecionar — qualquer consumer fora dela é exceção que precisa de justificativa. Sem grafo, a análise é discursiva e mais sujeita a omissão.
- Expected output: `GAPS` handoff from [handoff templates](references/handoff-templates.md), com seção `GRAPH_SIDE_EFFECTS` quando o grafo for usado.
- In `lean-delivery`, the orchestrator may skip a separate Final Validator pass only when all are true:
  - no core flow changed
  - no contract, schema, or shared-type blast radius remains
  - Review Council and Integration Checker both passed without significant concerns
  - the orchestrator states the reason for the skip explicitly in the final response

### 14. Closure Stage (Gate 4): Required Test and Documentation Updates

- After Final Validator approves, or after an explicit lean-delivery validator skip is justified, use `testing-strategy` and `agent-docs` to inspect the final diff and the repository surfaces touched by the feature.
- Verify that the final diff already contains relevant automated test changes and relevant documentation changes for the feature. If not, add them now.
- Verify whether unit, integration, E2E, and smoke coverage still match the final behavior.
- Verify whether the canonical documentation is accurate, including the relevant subset of `README.md`, runbooks, setup or env docs, API docs, architecture notes, operator docs, onboarding guides, `docs/testing-strategy.md`, and `docs/documentation-standards.md`.
- After any closing-stage test or documentation edits, rerun the affected automated checks and refresh the final evidence that supports the workflow outcome.
- Expected output: `CLOSURE` handoff from [handoff templates](references/handoff-templates.md).
- If the closing stage reveals missing behavior, missing repository test changes, missing repository documentation changes, contradictory docs, or invalid assumptions, route back to the smallest implementation or review stage that can fix the real issue.

### 14b. Gate 5: Performance (conditional)

- Disparar em features que tocam endpoints quentes, queries DB de hot path, loops em produção, ou superfícies sensíveis a latência.
- **Feature nova (sem baseline):** registrar baseline de p95/p99 inicial via ferramenta de benchmark (k6, autocannon, vegeta, ou equivalente); serve como referência futura.
- **Modificação (com baseline anterior):** comparar p95/p99 atual com baseline; reportar regressão percentual em endpoint quente.
- Regra de bloqueio: modificação com regressão > 10% em p95 → BLOQUEAR; 5-10% → REVISAR; sem regressão ou melhoria → PROSSEGUIR; feature nova sem baseline → registrar e prosseguir.
- Detalhes em `~/.claude/docs/quality-gates.md` seção "Gate 5: Performance".

### 15. Completion

- Before declaring the feature complete, run `superpowers:verification-before-completion` to confirm tests, lint, and build pass.
- When ready to merge or open a PR, invoke `superpowers:finishing-a-development-branch`.
- If this delivery should ship as a versioned release (tag, changelog, deploy), invoke `release-workflow` after the merge.

### 16. Reentry

- If Product Review fails, return to the user with scope changes instead of coding.
- If `plan-critic` blocks, return to Tech Lead planning.
- If implementation fails, return only the affected implementation slice.
- If tests fail, return to the relevant implementer first, then rerun Test Engineer.
- If Review Council, Integration Checker, Security Lens, Concurrency Lens, Functional QA, Design Audit, Accessibility, or Final Validator fails, return to the smallest stage that can address the gap.
- If the closing stage fails because tests or docs are outdated but the implementation is still sound, do the smallest necessary closure-only update, rerun affected checks, and refresh the late handoffs.
- If the closing stage reveals a product, implementation, or integration defect, return to the smallest earlier stage that can correct it, then rerun the late gates.
- Name each new pass `v2`, `v3`, and summarize what changed.

## Artifact Handling

- Default to markdown handoffs embedded in prompts and responses to avoid polluting the repo.
- If the user wants persisted artifacts, write:
  - `FEATURE.md`
  - `PLAN.md`
  - `RESEARCH.md`
  - `IMPLEMENTATION.md`
  - `TESTS.md`
  - `REVIEW.md`
  - `GAPS.md`
  - `CLOSURE.md`, when the final test and documentation stage needs to be persisted separately
  - `SPIKE.md`, in spike mode — this one defaults to persisted (the findings doc IS the deliverable), preferably under `docs/discovery/` next to the originating brief
- If persisting inside a repository, put them under a dedicated ignored folder such as `.claude/feature-workflow/<case-id>/`.

## Final Response

- Present results in workflow order:
  - Product Review
  - Research, if used
  - Plan (+ plan-critic verdict)
  - Implementation
  - Automated Tests
  - Review
  - Integration Check
  - Security (if triggered)
  - Concurrency (if triggered)
  - FinOps note (if triggered)
  - Functional QA (if triggered)
  - Design Audit (if triggered)
  - Accessibility (if triggered)
  - Final Validation
  - Closure Stage for repository test updates and documentation updates
- Call out assumptions, unresolved risks, and follow-up work to split into later features.
- If the workflow stopped before implementation, say that clearly.

## References

- [Gates and Routing](references/gates-and-routing.md)
- [Role Prompts](references/role-prompts.md)
- [Handoff Templates](references/handoff-templates.md)
