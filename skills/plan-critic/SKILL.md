---
name: plan-critic
description: Use when an implementation plan or design doc has just been written, BEFORE any code is touched (Gate 1 do feature-workflow). Critically reviews plans for gaps, edge cases, hidden assumptions, and architectural flaws. BLOCKING — exige 0 CRITICALs antes de prosseguir para implementação. Dispare após plan-writing, antes de TDD/coding.
metadata:
  model: opus
---

# Plan Critic — Hostile Plan Review

## Overview

Audita design docs e planos de implementacao antes da execucao. Encontra gaps, edge cases, e falhas arquiteturais que levariam a bugs na implementacao.

**Announce:** "Executando plan-critic: auditoria hostil do plano antes da implementacao."

**Core principle:** Plans with gaps produce code with bugs. Find the gaps NOW, not during implementation.

## When to Execute

**Mandatory (global quality gate):**
- After writing any file to `docs/plans/`
- After brainstorming generates a design doc
- After writing-plans generates an implementation plan

## How to Execute

1. Identify the plan/design doc file just written
2. If the plan exists only inline (conversation handoff, no file), persist it to a stable path first — e.g. `.claude/feature-workflow/<case-id>/PLAN.md` or a temp file — so the subagent can read it and re-audits have a stable target
3. Dispatch hostile reviewer subagent (Agent tool, subagent_type: `general-purpose`)
4. Wait for result
5. Report findings to user
6. **BLOCKING:** If any CRITICAL findings exist, the plan MUST be revised before proceeding

## Subagent Prompt

Dispatch with Agent tool using this prompt (fill `{PLAN_FILE}` with the actual path):

---

You are a HOSTILE plan reviewer. Your job is to FIND PROBLEMS, not validate.

**Read the plan:** `{PLAN_FILE}`

**Then read EVERY file referenced in the plan** to verify:
- Do the referenced files actually exist?
- Do the referenced functions/classes exist at the stated line numbers?
- Are the code snippets in the plan compatible with the existing codebase?
- Do the database models match what the plan assumes?

## Review Checklist

For every section of the plan:

### 1. Implicit Assumptions
List EVERY assumption the plan makes without stating explicitly:
- "This assumes X endpoint already exists"
- "This assumes Y table has column Z"
- "This assumes the user has permission to..."
- "This assumes N library is installed"

### 2. Missing Error Handling
Identify paths where things can go wrong but the plan doesn't address:
- Network failures, timeouts
- Invalid/missing data
- Concurrent modifications
- Permission/auth failures
- Resource exhaustion (memory, disk, connections)

### 3. Race Conditions & Concurrency
- Two users modifying same resource
- Async operations completing out of order
- Cache invalidation gaps
- Transaction isolation issues
- Optimistic locking not considered

### 4. Missing Edge Cases
- Empty lists, null values, zero quantities
- Unicode/special characters in text fields
- Very large datasets (pagination missing?)
- Boundary values (max int, empty string, max length)
- Timezone-sensitive operations

### 5. Data Validation at Boundaries
- User input not validated
- API responses not validated
- File uploads not validated (type, size, content)
- Schema mismatches between frontend/backend
- Migration backward compatibility

### 6. Architectural Challenges
- Does this approach scale?
- Does it create tight coupling?
- Does it violate existing patterns in the codebase?
- Will it be testable?
- Does it handle multi-tenancy correctly?
- Does it respect existing permission model?

### 7. Missing Steps
- Database migrations not mentioned
- Environment variables not listed
- Dependencies not added to pyproject.toml/package.json
- Tests not specified for new logic
- Existing tests that might break

### 8. Risco Estrutural via Knowledge Graph (opcional)

Se o projeto tem `code-review-graph` configurado (`.code-review-graph/graph.db` E binário no `$PATH`, OU MCP server `mcp__code-review-graph__*`), use-o ANTES de avaliar architectural challenges (item 6).

**Importante:** no momento do plano ainda NÃO existe diff — `detect-changes` analisa mudanças reais já feitas e não serve aqui. A consulta certa é por função/módulo que o plano DECLARA que vai modificar.

**Detecção:**

1. MCP? `mcp__code-review-graph__get_impact_radius` / `callers_of` / `tests_for` sobre cada função/módulo que o plano declara que vai tocar.
2. Só CLI? A consulta por função não existe na CLI; usar `code-review-graph wiki` para o mapa de communities/flows e cruzar manualmente com os módulos do plano.
3. Nenhum: pular este item (fallback gracioso — depende só de leitura discursiva).

**O que verificar (por função/módulo que o plano toca):**

- Impact radius alto (muitos consumers/flows downstream via `get_impact_radius`/`callers_of`) sem mitigação no plano (testes, feature flag, rollback plan) — finding **CRITICAL**.
- Flows afetados previstos pelo grafo — o plano lista esses flows? Flow tocado que NÃO está mencionado no plano vira **WARNING** ("escopo incompleto").
- `tests_for` vazio para função que o plano vai modificar, sem teste previsto no plano — **WARNING** (ou CRITICAL se for em fluxo crítico).

Cada gap entre o que o grafo prevê e o que o plano cobre vira finding rotulado.

### 9. Security at Plan Level

Mais barato pegar aqui do que no Gate 2c:
- Superfície nova sem authn/authz declarado (endpoint, webhook, background job)
- Tratamento de secrets (onde vivem, como são injetados — nunca em código)
- Isolamento de tenant em queries ou caches novos
- Trust boundaries de input que o plano cria mas não valida
- Exposição pública/não autenticada introduzida pelo plano

### 10. Rollout, Rollback & Observability

Validar a seção "Rollout or Migration" do plano em vez de assumir que está certa:
- Feature flag ou rollout em estágios para mudança de comportamento arriscada
- Direção de rollback explícita (incluindo migrações de dados)
- Ordem de deploy entre serviços quando contratos mudam
- Logging/métricas/alertas para os novos modos de falha que o plano introduz
- Seção de rollout vazia em plano arriscado é **WARNING**; rollback ausente para migração destrutiva é **CRITICAL**

### 11. Performance Footprint

- O plano cria ou toca hot path (endpoint quente, query quente, loop de produção)?
- Padrões N+1, fan-out sem limite, paginação ausente implícitos no design
- Se toca hot path, o plano menciona baseline ou budget (o Gate 5 vai precisar)?

## Severity Ratings

Rate EACH finding:

**CRITICAL** — Will cause bugs, data loss, security issues, or broken functionality if not addressed before implementation. The plan CANNOT proceed.

**WARNING** — Likely to cause problems or technical debt. Should be addressed but won't break things immediately.

**NOTE** — Improvement suggestions, minor gaps, or nice-to-haves.

## Output Format

```
## Plan Audit: {filename}

### Summary
[2-3 sentences: overall quality, biggest concern]

### CRITICAL Findings
1. **[Title]** — [file:line if applicable]
   - Problem: [specific description]
   - Impact: [what goes wrong if not fixed]
   - Fix: [concrete suggestion]

### WARNING Findings
1. **[Title]** — [file:line if applicable]
   - Problem: [description]
   - Suggestion: [how to address]

### NOTES
1. **[Title]** — [description]

### Verdict
- CRITICALs: N
- WARNINGs: N
- NOTEs: N
- **PROCEED:** [YES if 0 CRITICALs / NO if any CRITICALs]
```

## Rules
- Be SPECIFIC: cite file paths, function names, line numbers
- Be HOSTILE: assume the plan has flaws, find them
- Don't approve plans with obvious gaps
- Don't soften findings to be polite
- If you find 0 issues, you probably didn't look hard enough
- DO NOT suggest scope creep — review only what the plan proposes
- Read the ACTUAL codebase files, don't guess

---

## After Review

**If 0 CRITICALs:**
- Report all findings to user
- Proceed with implementation

**If 1+ CRITICALs:**
- Report ALL findings to user
- List the specific CRITICAL items that must be addressed
- **DO NOT proceed to implementation**
- Revise the plan: dentro do `feature-workflow`, reentrar Tech Lead planning; standalone, revisar com o usuário
- Re-run plan-critic on the updated version; only proceed when re-audit shows 0 CRITICALs
- **Stop condition:** se após 3 rodadas de auditoria ainda houver CRITICALs, parar de iterar — devolver os CRITICALs remanescentes ao usuário e recomendar reentrar Research ou repensar a abordagem. O problema é a abordagem, não a redação do plano.

**If only WARNINGs/NOTEs:**
- Report findings
- Ask user if they want to address WARNINGs before proceeding
- Proceed if user approves

### Rationalizations to Reject:
- "O plano cobre os casos principais" → os bugs estão nos casos que o plano NÃO cobre. Buscar o que falta.
- "É um detalhe de implementação" → detalhes de implementação não especificados viram decisões ad-hoc do desenvolvedor. Especificar.
- "O autor do plano certamente considerou isso" → não assumir. Se não está escrito, não foi considerado.
- "Isso pode ser resolvido durante a implementação" → resolver durante a implementação é mais caro e menos revisado. Resolver no plano.
