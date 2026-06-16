---
name: bug-workflow
description: Orchestrate role-based bug resolution through Detective, Bug Fixer, and Impact Reviewer. Use when the user reports a bug, failing test, regression, Sentry issue, GitHub issue, or an ACTIVE PRODUCTION ERROR/INCIDENT (mentions of "erro em produção", "prod caiu", "production is down", outage — these trigger incident mode: mitigate first, investigate after). Default path is structured root-cause analysis first, then a minimal fix with regression coverage, then side-effect review. Invoking `bug-workflow` is explicit permission to use subagents for these roles.
user-invocable: true
---

# Bug Workflow

Run bug work in three explicit roles:
- Detective investigates root cause and scope without fixing.
- Bug Fixer writes the regression test first, applies the minimum fix, and proves the bug is resolved.
- Impact Reviewer searches for side effects, adjacent breakage, and repeated patterns elsewhere.

Finish with a separate closure stage that guarantees relevant repository test changes and relevant repository documentation changes before completion.

Keep the main agent as the orchestrator. Launch subagents via the `Agent` tool for the defined roles. If a role cannot be delegated, emulate it sequentially in the orchestrator and keep the same gates.

## Helper Skills Used

These helper skills are available locally and should be invoked when their lens applies:
- `superpowers:systematic-debugging`
- `superpowers:using-git-worktrees`
- `superpowers:test-driven-development`
- `superpowers:verification-before-completion`
- `superpowers:finishing-a-development-branch`
- `testing-strategy`
- `agent-docs`
- `local-code-review`
- `qa-engineer`
- `whitebox-pentest`

Invoke `integration-checker` via the `Agent` tool (subagent, not skill).

## Knowledge Graph Pre-Scan (opcional, recomendado)

Se o projeto tem `code-review-graph` instalado (`.code-review-graph/graph.db` presente E daemon rodando OU MCP server registrado em `.mcp.json`), use o grafo nos estágios 2 (Detective) e 4 (Impact Reviewer) para transformar análise discursiva em fato estrutural.

**Detecção (na ordem):**

1. **MCP tool disponível?** Procurar tools com prefixo `mcp__code-review-graph__*` no escopo. Se sim, usar via tool call nativo.
2. **CLI disponível?** `test -f .code-review-graph/graph.db && command -v code-review-graph` — se ambos verdadeiros, usar CLI.
3. **Nenhum dos dois:** pular — o workflow segue funcional sem grafo (fallback gracioso).

**Comandos canônicos (CLI):**

- `code-review-graph detect-changes --base BASE_SHA` — blast radius do diff (JSON com `risk_score`, `changed_functions`, `affected_flows`, `test_gaps`)
- `code-review-graph status` — confirmar que grafo está fresco (commit indexado próximo ao HEAD)

Se o daemon estiver rodando, o grafo já está atualizado em background; pular `update` manual.

## Subagent Mapping

| Role | subagent_type |
|------|---------------|
| Detective (analysis) | `Explore` or `general-purpose` |
| Bug Fixer (implementation) | `general-purpose` |
| Impact Reviewer (analysis) | `Explore` or `general-purpose` |

Always use `TodoWrite` to track each role as a task.

## Role Boundaries

- The orchestrator owns intake, local-context hygiene, delegation, gate enforcement, integration, and the final summary.
- The orchestrator should gather only enough local context to produce a trustworthy dossier: nearest instructions, exact entrypoints, worktree state, and issue text/comments if available.
- Root-cause analysis belongs to Detective. Do not pre-solve the bug in the intake phase unless a minimal sanity check is needed to avoid poisoning the handoff.
- Bug Fixer owns the failing test, the minimal patch, and proof that important existing behavior still holds.
- Impact Reviewer owns side effects, repeated-pattern search, and runtime or operational dependency review when the patch touches context propagation, headers, filesystem paths, caching, metrics, or deploy assumptions.
- The orchestrator owns the final audit of project automated tests and existing documentation after the fix, review, and optional hardening passes are stable.
- The orchestrator owns the final guarantee that any code-changing bugfix leaves the repository with relevant automated test changes and relevant documentation changes.

## Quick Start

When the user invokes `bug-workflow`:
1. Build a compact bug dossier from the user report, failing test, Sentry data, or GitHub issue.
2. Decide whether the user wants:
   - full workflow by default
   - lean fix path for localized low-risk bugs
   - Detective only, when they ask to investigate only
   - review rerun, when they already have a fix and only want impact analysis
3. Read [severity and reentry rules](references/severity-and-reentry.md).
4. Read [role prompts](references/role-prompts.md).
5. Read [handoff templates](references/handoff-templates.md).

## Orchestration Rules

- Treat `bug-workflow` as explicit approval to dispatch subagents via the `Agent` tool for the defined roles.
- Use analysis subagents (`Explore`, `general-purpose`) for Detective and Impact Reviewer.
- Prefer an implementation subagent (`general-purpose`) for Bug Fixer when delegation will not stall the critical path. For tiny, localized fixes or stalled delegated work, the orchestrator may emulate the Bug Fixer role locally and should note the deviation.
- For code-changing bug fixes, prefer a dedicated git worktree before Bug Fixer edits files (use `superpowers:using-git-worktrees`).
- When creating worktrees, place them under `<repo-root>/.worktrees/` inside the project. Ensure `.gitignore` covers `.worktrees/`.
- Skip the worktree only when the user explicitly wants the current workspace, or when the current checkout is already an isolated worktree or otherwise intentionally dedicated to the fix.
- Keep work sequential unless there is safe sidecar work that does not block the next gate.
- Do not let Bug Fixer start before Detective produces a complete investigation handoff.
- Do not skip Impact Reviewer, even for small fixes.
- Use helper skills only when they buy confidence:
  - `integration-checker` (subagent) for wiring or contract-sensitive fixes
  - `local-code-review` for broader diffs or risky logic changes
  - `qa-engineer` for user-facing regressions with important runtime behavior
  - `whitebox-pentest` for auth, public endpoint, tenant, or sensitive-data bugs
- Do not allow Bug Fixer to refactor adjacent code or widen scope.
- Do not let any role revert unrelated user changes.
- Treat any solution proposed by the user, issue, or prior agent as an unverified hypothesis until Detective confirms it.
- If a delegated role stalls or returns an incomplete handoff, keep the gate and continue locally rather than silently skipping the role.
- When the user is validating the workflow itself, keep a short divergence log: where the orchestrator overreached, where a role missed something, and whether the gate caught it.
- Use `testing-strategy` to decide which repository tests must change beyond the minimum regression proof.
- Use `agent-docs` to decide which canonical documentation must change because of the fix.
- Do not treat the Bug Fixer regression proof and Impact Reviewer pass as sufficient to close the work; the final diff must also include relevant automated test changes and relevant documentation changes.
- If those mandatory test or documentation changes are still missing after the fix path stabilizes, add them before completion and rerun the affected verification commands for fresh evidence.
- If the closing stage exposes an incomplete fix, wrong root cause, or broken preserved invariant, reenter the smallest earlier role instead of papering over the issue.

## Workflow

### 1. Intake and Triage

- Normalize the bug into a one-page dossier:
  - expected behavior
  - actual behavior
  - reproduction steps
  - environment
  - urgency
  - known logs, stack traces, issue links, or screenshots
- Include exact technical anchors when known: request path, command, entrypoint file, failing test, or sample artifact path.
- Separate facts from unverified hypotheses. If the issue or user proposes a fix, record it as a hypothesis, not as the direction.
- Record important existing behavior or invariants that the fix must preserve.
- If the user provided a GitHub issue link, pull the issue text and comments before dispatching.
- If fetching issue text, telemetry, or comments fails, note that failure explicitly in the dossier.
- If reproduction is incomplete but the bug is still actionable, note assumptions and open questions explicitly.

### 1b. Severity Classification

Classificar a severidade do bug usando esta tabela (paridade com `references/severity-and-reentry.md`):

| Severidade | Sintoma | Postmortem | Communication | SLA fix |
|------------|---------|------------|---------------|---------|
| `critica` | Prod down, dados corrompidos, segurança comprometida, caminho de receita de produção quebrado, P0 paging | Obrigatório | Obrigatória, < 15min primeiro update | < 4h |
| `alta` | Funcionalidade core quebrada sem workaround, P1 | Obrigatório | Obrigatória, < 1h primeiro update | < 24h |
| `media` | Funcionalidade não-core ou com workaround, P2 | Opcional | Não obrigatória | < 1 semana |
| `baixa` | Cosmético, edge case raro, P3 | Não | Não | Best-effort |

A severidade dispara braços diferentes (Stages 5b Postmortem e 5c Communication) e a janela de SLA. Registrar a severidade no dossier de Intake.

### 1c. Mitigation (condicional — modo incidente: erro em produção com impacto ativo)

Disparado quando o usuário menciona erro/queda em produção com impacto em andamento ("erro em produção", "prod caiu", outage ativo) — normalmente sev `critica` ou `alta`.

**Princípio: estancar o sangramento ANTES de investigar.** O Detective fica em espera até o impacto parar.

- Identificar a menor ação reversível que para o impacto no usuário: rollback para o último deploy bom, desligar feature flag, desabilitar a rota/feature afetada, scale up, bloquear tráfego ofensor, restart.
- **Ações em produção exigem confirmação do usuário** antes de executar (é o prod dele), a menos que ele já tenha autorizado explicitamente no pedido.
- Mitigação NÃO é o fix: registrar o que foi aplicado (ação, horário, evidência de que o impacto parou) — alimenta o Postmortem (seção Mitigação) e deve ser revertida/limpa quando o fix permanente subir.
- Verificar que o impacto parou (métrica, monitor, reprodução) antes de liberar o Detective.
- Se a mitigação não estancar o impacto, tentar a próxima menor ação; se nada estancar, escalar ao usuário imediatamente.
- Communication (5c) já está rodando desde o 1b; o update de mitigação aplicada é obrigatório.
- Com o impacto estancado, seguir o fluxo normal: Detective → Bug Fixer → Impact Reviewer, sem pressão de prod down. Postmortem (5b) é obrigatório em modo incidente.
- **Anti-pattern:** declarar o trabalho concluído na mitigação. O workflow só termina com root cause confirmada, fix permanente, regression test e Closure.

### 2. Detective

- Launch Detective with the role prompt from [role-prompts](references/role-prompts.md).
- Invoke the `superpowers:systematic-debugging` helper skill inside the Detective subagent: no fixes before root cause.
- **Knowledge Graph Pre-Scan (se disponível):** ANTES de hipotetizar root cause, pedir ao Detective para:
  - Identificar função/módulo suspeito a partir de stack trace, log, ou descrição do bug.
  - Mapear o blast radius estrutural da função suspeita via `mcp__code-review-graph__get_impact_radius` / `callers_of` / `tests_for` — quais consumers a chamam, quais flows passam por ela, quais funções relacionadas têm gap de teste.
  - Usar `detect_changes` (MCP tool, ou CLI `code-review-graph detect-changes --base <commit>`) apenas quando há janela de regressão conhecida (commit suspeito via git bisect/blame ou deploy recente) — `--base HEAD~1` mapeia o diff do último commit, não a função suspeita.
  - Usar o output como SEED da investigação, não como conclusão. O grafo diz ONDE olhar; o Detective ainda precisa provar o root cause.
- Expected output: `INVESTIGATION` handoff in the template from [handoff-templates](references/handoff-templates.md), enriquecido com seção `GRAPH_SEED` (consumers, flows, test gaps das funções suspeitas) quando o grafo for usado.
- Require Detective to call out what behavior must stay true after the fix, not only what is broken now.
- If Detective cannot reach a credible root cause, stop and return the investigation instead of guessing.
- If Detective concludes the symptom is expected behavior or missing functionality (a feature request, not a defect), stop and route to `/discovery` (or `/feature` when the scope is already clear), handing the investigation over as seed — mirror of the discovery-workflow Stage 0 triage. In lean-fix mode, escalate to the calling orchestrator instead (anti-loop rule).

### 2b. Confirmação de exploitabilidade (condicional — root cause security-related)

- Se o Detective classificar a root cause como security-related (injection, authz bypass, data leak, race em fluxo sensível como pagamento), rodar uma triagem TP/FP inline ANTES de lançar o Bug Fixer (mesma rubrica do `whitebox-pentest` §3.3: reafirmar o claim → rastrear o data flow → provar exploitabilidade → veredito).
- Objetivo: confirmar exploitabilidade com evidência documentada e evitar que o Bug Fixer trabalhe em falso positivo.
- Veredito TRUE POSITIVE → seguir para o Bug Fixer com a evidência anexada ao handoff de investigação.
- Veredito FALSE POSITIVE → documentar a refutação; se o sintoma reportado persistir, reentrar Detective com hipótese não-security; caso contrário, encerrar e reportar.

### 3. Bug Fixer

- Launch Bug Fixer only after a complete Detective handoff.
- Prepare or confirm the dedicated worktree before Bug Fixer edits files.
- Invoke `superpowers:test-driven-development` in the Bug Fixer subagent.
- Require regression test first, then the minimum fix, then validation.
- Require Bug Fixer to protect the preserved behavior or invariants identified by Detective.
- Require Bug Fixer to add or update relevant repository tests beyond the single regression test when the stack family or risk profile demands it (use `testing-strategy`).
- If Bug Fixer cannot prove the test fails before the fix, require an explicit reason instead of silently proceeding.
- If the bug hits a core flow, require a smoke test or update an existing smoke path.
- Expected output: `FIX` handoff in the template from [handoff-templates](references/handoff-templates.md).

### 4. Impact Reviewer

- Launch Impact Reviewer with the Bug Fixer handoff plus the Detective handoff.
- Require dependency tracing, adjacent feature review, and search for the same bug pattern elsewhere.
- **Knowledge Graph Same-Pattern Search (se disponível):** em vez de grep discursivo:
  - Usar `mcp__code-review-graph__search_similar_signatures` para listar funções com signature semelhante à que continha o bug (não há equivalente na CLI — sem MCP, cair para grep tradicional).
  - Para cada função encontrada, validar manualmente se o mesmo defeito existe lá (o grafo só diz "parecidas" — humano decide se é mesma classe de bug).
  - Listar as candidatas na seção `GRAPH_SIMILAR_FUNCTIONS` do handoff `IMPACT` com decisão final (mesmo bug / não / inconclusivo) para cada uma.
- When relevant, require a runtime and operational check: request-context assumptions, env/config dependencies, background jobs, logging paths, cache keys, metrics keys, Nginx or proxy headers, and cleanup or rotation behavior.
- Expected output: `IMPACT` handoff in the template from [handoff-templates](references/handoff-templates.md).

### 5. Optional Hardening Lenses

- Add `integration-checker` (subagent) when the bug fix changes:
  - routes or consumers
  - middleware or headers
  - shared types, DTOs, schemas, or payloads
  - env/config or background-job wiring
- Add `local-code-review` when the fix diff is no longer tiny or the logic risk is broader than one local bug patch.
- Add `qa-engineer` when the bug is user-facing and the fix changes meaningful page or flow behavior.
- Add `whitebox-pentest` when the bug touches auth, authorization, tenancy, public endpoints, uploads, secrets, sensitive data, or LLM actions. Its HIGH/CRITICAL findings pass through the skill's inline TP/FP triage (§3.3) before any blocking decision.
- Add a performance check when the fix touches a hot path (hot endpoint, hot DB query, production loop): compare p95 with the previous baseline or run a targeted benchmark; regression > 10% in p95 → reenter Bug Fixer (same rule as feature-workflow Gate 5).

### 5b. Postmortem (condicional — sev `critica`/`alta`)

- Disparar após Stage 4 (Impact Reviewer) quando severidade for `critica` ou `alta`.
- Skill canônica: `postmortem-writer` (Phase 2.5 da roadmap SDLC; quando existir, usa template Google SRE Workbook + Etsy debrief).
- **Fallback inline** (enquanto `postmortem-writer` skill não existir): produzir markdown com 5 seções:
  1. **O que quebrou** — descrição factual do impacto, métricas afetadas, janela de duração
  2. **Por que quebrou** — root cause identificada (não múltiplas teorias)
  3. **Detecção** — como descobriu (alerta, usuário, monitor, ad-hoc), tempo entre incidente e detecção
  4. **Mitigação** — ação aplicada para parar o sangramento, antes do fix permanente
  5. **Action items** — lista com owner + deadline para prevenir recorrência (não vagos como "melhorar monitoramento")
- Salvar em `docs/postmortems/YYYY-MM-DD-<slug>.md` ou caminho equivalente do repo.
- Reentry rule: se postmortem expor que root cause estava errada → reentrar Detective (Stage 2). Se expor scope errado → reentrar Bug Fixer (Stage 3).
- Output: `POSTMORTEM` handoff.

### 5c. Communication (condicional — sev `critica`/`alta`)

- Disparar **imediatamente após Stage 1b (Severity Classification)** e correr em paralelo aos Stages 2-4 (não esperar fim do fix) — sev `critica` exige primeiro update < 15min, antes mesmo do Detective concluir. Cadência depende da severidade.
- Skill canônica: `incident-communication` (Phase 4.5c da roadmap SDLC; quando existir, templates ricos por canal — Slack, status page, email).
- **Fallback inline** (enquanto `incident-communication` skill não existir):
  - **Sev `critica`** (cadência < 15min):
    - Update inicial: "Estamos cientes de [issue]. Investigando ativamente. Próximo update em 15min."
    - Update de progresso: "Identificamos [hipótese]. Aplicando [mitigação]. Próximo update em 15min."
    - Update de resolução: "[Issue] mitigada. Investigando root cause. Postmortem em 5 dias úteis."
  - **Sev `alta`** (cadência < 1h):
    - Update inicial: "Identificamos [issue]. Próximo update em 1h."
    - Update de resolução: "[Issue] corrigida. Detalhes no postmortem."
  - **Sev `media`/`baixa`**: skip estágio.
- Canais: status page primário + Slack interno + email para stakeholders externos quando aplicável.
- Reentry rule: se comm revelar entendimento errado do escopo do incidente → reentrar Detective.
- Output: `COMMUNICATION` handoff (lista de updates publicados, canais, timestamps).

### 6. Closure Stage: Required Test and Documentation Updates

- After Impact Reviewer and any optional hardening lenses pass, use `testing-strategy` and `agent-docs` to inspect the final diff and the repository surfaces touched by the bug fix.
- Verify that the final diff includes relevant automated test changes and relevant documentation changes for the fixed behavior. If not, add them now.
- Verify whether current automated coverage still matches the fixed behavior, preserved invariants, nearby regressions, and any smoke expectations that the bug affects.
- Verify whether current documentation is still accurate, including the relevant subset of `README.md`, troubleshooting guides, runbooks, API docs, setup or env docs, support notes, incident docs, `docs/testing-strategy.md`, and `docs/documentation-standards.md`.
- After any closing-stage test or documentation edits, rerun the affected automated checks and refresh the evidence used in the final workflow summary.
- Expected output: `CLOSURE` handoff in the template from [handoff-templates](references/handoff-templates.md).
- If the closing stage reveals a deeper fix gap, missing repository test changes, missing repository documentation changes, or a wrong root-cause assumption, route back to Detective or Bug Fixer instead of hiding it with docs or tests.

### 7. Completion

- Before declaring the bug fixed, run `superpowers:verification-before-completion` to confirm the regression test plus nearby suite pass.
- When ready to merge or open a PR, invoke `superpowers:finishing-a-development-branch`.

### 8. Reentry

- If Impact Reviewer returns `AJUSTES OBRIGATORIOS`, decide the smallest loop:
  - return to Bug Fixer when root cause still stands and only the implementation is insufficient
  - return to Detective when the fix exposed a weaker or wrong root-cause hypothesis
- After any fix revision, rerun Impact Reviewer and any optional hardening lens that was previously triggered.
- If the closing stage finds only outdated tests or docs, do the smallest necessary closure-only update, rerun affected checks, and refresh the final evidence.
- If the closing stage exposes a wrong root cause or incomplete implementation, return to the smallest earlier role that can fix the actual defect, then rerun the late gates.
- Keep iteration history short and explicit. Name each pass `v2`, `v3`, and summarize what changed.

## Modos de Invocação

### Modo padrão (full)

Disparado por: usuário invoca `/bug` diretamente, GitHub issue, Sentry issue, regressão reportada.

Fluxo completo: Intake (com Severity Classification) → [Communication 5c inicia aqui se sev `critica`/`alta` e corre em paralelo aos estágios seguintes] → Detective → [confirmação de exploitabilidade 2b se root cause security-related] → Bug Fixer → Impact Reviewer → [optional hardening] → [Postmortem 5b se sev `critica`/`alta`] → Closure → Completion.

### Modo incidente (erro em produção com impacto ativo)

Disparado por: usuário menciona erro/queda **em produção** com impacto em andamento — "erro em produção", "prod caiu", "usuários sem acesso agora", alerta P0/P1 ativo.

Fluxo: Intake compacto (com Severity Classification) → [Communication 5c inicia imediatamente] → **Mitigation (1c) primeiro** → impacto estancado → Detective → [confirmação de exploitabilidade 2b se security-related] → Bug Fixer → Impact Reviewer → [optional hardening] → Postmortem 5b (obrigatório) → Closure → Completion.

Diferenças vs modo padrão: mitigação vem ANTES do Detective; Communication e Postmortem são obrigatórios; ações em produção pedem confirmação do usuário. Depois que o impacto para, o restante segue idêntico ao fluxo completo.

### Modo lean-fix (invocação programática)

Disparado por: outro workflow invoca bug-workflow programaticamente (ex.: `/incident-workflow` Phase 2.5 da roadmap SDLC, estágios 5 ou 6).

Fluxo: pula Intake; recebe contexto pré-pronto via handoff `INCIDENT_CONTEXT.md` (severity já classificada, mitigation já aplicada, evidence coletada); vai direto Detective com contexto. Continua Bug Fixer → Impact Reviewer → Closure (sem 5b/5c — esses ficam com o orchestrator chamador).

**Anti-loop:** modo lean-fix nunca invoca outro workflow de volta. Se Detective concluir que sintoma é feature request (não bug), abortar e escalar para o orchestrator chamador.

**Handoff de saída:** ao concluir Closure, devolver controle ao workflow chamador com `BUG_FIX_RESULT.md` contendo: root cause confirmada, fix aplicado, regression test, files modified, eventuais hardening lenses executadas.

## Artifact Handling

- Default to markdown handoffs embedded in prompts and responses to avoid polluting the repo.
- If the user asks to persist artifacts, write `BUG.md`, `INVESTIGATION.md`, `FIX.md`, and `IMPACT.md` under a user-provided folder or a dedicated workflow folder such as `.claude/bug-workflow/<case-id>/`.
- Add `CLOSURE.md` when the final test and documentation stage needs to be persisted separately.
- If persisting inside the repository, ensure the folder is ignored before leaving it behind.

## Final Response

- Present findings in workflow order: Detective, Bug Fixer, Impact Reviewer, Closure Stage.
- Include concrete evidence, not generic summaries.
- Call out any assumptions, remaining risk, or follow-up bugs to file separately.
- If the user was validating the workflow itself, include a brief critique of the workflow: what held up, what overreached, and what should change.
- If the workflow only completed investigation, say so clearly and stop there.

## References

- [Severity and Reentry](references/severity-and-reentry.md)
- [Role Prompts](references/role-prompts.md)
- [Handoff Templates](references/handoff-templates.md)
