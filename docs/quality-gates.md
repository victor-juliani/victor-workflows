# Quality Gates — Referência Detalhada

Onze gates formais (0, 0b, 1, 2, 2b, 2c, 3, 3b, 3c, 4, 5) usados como lentes dentro de `feature-workflow` e `bug-workflow`. Este arquivo detalha cada lente — regras de bloqueio, como invocar, quando pular.

Os workflows (`/feature`, `/bug`) já embutem a ordem e reentrada. Leia este arquivo quando precisar do detalhe de uma lente específica.

## Gate 0: Product Review (dentro de `feature-workflow`)

**Quando:** após o feature dossier, antes do plano.

**Como:**
1. Launch Product Reviewer com prompt de `references/role-prompts.md` do feature-workflow
2. Invocar skill `product-review` dentro do subagente
3. Avaliar 10 dimensões de produto (clareza do problema, UX, escopo, métricas, riscos)
4. Classificar escopo: EXPANSÃO | SELETIVO | MANTER | REDUZIR
5. Computar scorecard 1-5 por dimensão

**Regra de bloqueio:**
- **Média ≥ 3.5 e sem dimensão ≤ 2** → APPROVE
- **Média ≥ 3.0 ou alguma dimensão ≤ 2** → APPROVE COM AJUSTES obrigatórios
- **Média < 3.0** → REJECT — não prosseguir sem resolver

**Não executar:** refactoring técnico, bugfix, infra sem impacto no usuário.

## Gate 0b: Architecture Review (dentro de `feature-workflow`, condicional)

**Quando:** após Gate 0 (Product Review), antes do plano detalhado, em features estruturalmente significativas — cross-module, novo serviço, mudança de arquitetura, migração técnica, ou feature core do produto.

**Como:**
1. Invocar skill `architect-review`
2. Skill produz Decisão Arquitetural com Findings rotulados CRITICAL/WARNING/NOTE (vide rubrica em `architect-review/SKILL.md`)
3. Avaliar mapping de ação agregada

**Regra de bloqueio:**
- **1+ CRITICAL** → BLOQUEAR — revisar plano antes de Gate 1
- **0 CRITICAL + 1+ WARNING** → REVISAR — endereçar antes de Gate 1
- **Apenas NOTEs** → PROSSEGUIR para Gate 1

**Não executar:** mudanças localizadas em 1 arquivo, refactoring sem mudança arquitetural, bugfix.

## Gate 1: Plan Critic (dentro de `feature-workflow`)

**Quando:** após Tech Lead produzir o plano, antes da aprovação do usuário.

**Como:**
1. Invocar skill `plan-critic`
2. Skill despacha subagente hostile reviewer (Agent tool, `general-purpose`)
3. Subagente lê o plano + arquivos referenciados no codebase
4. Retorna findings: CRITICAL / WARNING / NOTE

**Regra de bloqueio:**
- **0 CRITICALs** → prosseguir para aprovação do usuário e implementação
- **1+ CRITICALs** → BLOQUEAR. Revisar plano, re-rodar plan-critic. Só prosseguir com 0 CRITICALs
- **Apenas WARNINGs/NOTEs** → reportar, prosseguir se aprovado

## Gate 2: Local Code Review (dentro de `feature-workflow` e `bug-workflow`)

**Quando:** após implementação, como parte do Review Council.

**Como:**
1. Invocar skill `local-code-review`
2. Skill identifica branch base e obtém `git diff BASE...HEAD`
3. Despacha 5 agentes Sonnet em paralelo:
   - Compliance com CLAUDE.md
   - Scan de bugs óbvios
   - Contexto de git blame/history
   - Comentários de PRs anteriores nos mesmos arquivos
   - Compliance com comentários no código
4. Cada issue recebe score 0-100 por agente Haiku
5. Só issues com confiança ≥ 80 são reportadas

**Regra de bloqueio:**
- **Issues Critical (score ≥ 80)** → corrigir ANTES de commit/merge
- **Issues Important (score ≥ 80)** → corrigir antes de prosseguir
- **Issues Minor** → anotar, corrigir quando conveniente

**Nota:** Para review de PRs já criados no GitHub, usar `/code-review` (plugin com 4 agentes paralelos).

## Gate 2b: Integration Checker (dentro de `feature-workflow` e `bug-workflow`)

**Quando:** após Gate 2 aprovar, antes de QA.

**Como:**
1. Despachar agente `integration-checker` via `Agent` tool
2. Agente valida wiring entre módulos:
   - Export→Import chains (código órfão?)
   - Rotas de API consumidas (rota definida mas nunca chamada?)
   - Auth/middleware aplicado (rota sensível sem proteção?)
   - Env vars declaradas (referenciada mas não está em .env.example?)
   - Fluxo ponta-a-ponta conectado (schema mismatch?)
3. Retorna findings: CRITICAL / WARNING / NOTE

**Regra de bloqueio:**
- **0 CRITICALs** → prosseguir para QA
- **1+ CRITICALs** (rota sem auth, fluxo quebrado) → corrigir antes de prosseguir
- **Apenas WARNINGs** → reportar, prosseguir se aprovado

**Não executar:** mudanças isoladas em um único arquivo sem dependências externas.

## Gate 2c: Whitebox Pentest (condicional)

**Quando:** feature toca auth, sessões, uploads, pagamentos, dados sensíveis, LLM, public endpoints. Dentro de `feature-workflow` após Integration Checker; em `bug-workflow` como lente opcional.

**Como:**
1. Invocar skill `whitebox-pentest`
2. Rodar SAST (Semgrep/Bandit/equivalente)
3. Reasoning sobre pontos não cobertos por SAST (authz, lógica de negócio, concorrência, LLM)
4. Produzir relatório priorizado por exploit chain
5. Triar cada finding HIGH/CRITICAL com a rubrica TP/FP inline antes de aplicar a regra de bloqueio

**Pré-bloqueio (triagem TP/FP inline):** cada finding HIGH/CRITICAL passa pela triagem de falso-positivo embutida no `whitebox-pentest` (§3.3 — claim restatement → data-flow trace → prova de exploitabilidade → veredito). Só TRUE POSITIVE conta para o gate; FALSE POSITIVE fica documentado no relatório e fora do bloqueio.

**Regra de bloqueio:**
- **Critical/High (CVSS ≥ 7.0) confirmado TRUE POSITIVE** → corrigir antes de prosseguir
- **Medium/Low (CVSS < 7.0)** → anotar no relatório, decidir com usuário

Segue OWASP WSTG v4.2, ASVS v4.0, SANS/CWE Top 25, CVSS v3.1.

## Gate 3: QA Funcional (dentro de `feature-workflow`)

**Quando:** após Gate 2 (Review), Gate 2b (Integration) e lentes condicionais (2c, concorrência) aprovarem, quando há interface ou endpoints interativos. O Test Engineer (testes automatizados) roda antes, logo após a implementação — Gate 3 é o QA funcional sobre código já estabilizado.

**Como:**
1. Invocar skill `qa-engineer`
2. Testar fluxos (happy path, validação, estados, navegação, edge cases)
3. Computar health score (8 categorias, escala 0-10)
4. Auto-fix bugs mecânicos, documentar bugs que precisam de decisão

**Regra de bloqueio:**
- **Score ≥ 8.0 (A/B)** → PROSSEGUIR
- **Score 6.5-7.9 (C)** → corrigir bugs críticos, re-testar
- **Score < 6.5 (D/F)** → BLOQUEAR

**Não executar:** mudanças de infra sem interface, refactoring sem mudança de comportamento.

## Gate 3b: Design Audit (condicional, junto com Gate 3)

**Quando:** implementação frontend significativa, skill `frontend-design` foi usada.

**Como:**
1. Invocar skill `frontend-auditor`
2. Capturar screenshots em 3 breakpoints (mobile, tablet, desktop)
3. Avaliar 12 categorias visuais (102 itens), nota A-F
4. Listar top 5 problemas por impacto visual

**Regra de bloqueio:**
- **Nota ≥ B** → PROSSEGUIR
- **Nota C** → ajustes menores recomendados, prosseguir se aprovado
- **Nota D/F** → REVISÃO NECESSÁRIA antes de lançar

## Gate 3c: Accessibility (dentro de `feature-workflow`, condicional)

**Quando:** features com UI significativa, junto com ou logo após Gate 3 (QA Funcional). Depende do estado do skill `a11y-auditor` (Phase 4.4 da roadmap).

**Como (fallback — enquanto `a11y-auditor` skill não existe):**
1. Invocar `frontend-auditor`
2. Filtrar resultado para a categoria a11y específica (1 das 12 categorias avaliadas)
3. Aplicar regra de bloqueio sobre a nota isolada da categoria a11y

**Como (após Phase 4.4 — `a11y-auditor` skill criada):**
1. Invocar skill `a11y-auditor`
2. Audita WCAG AA/AAA dedicado em ~50 itens
3. Aplicar regra de bloqueio direta

**Regra de bloqueio:**
- Nota a11y ≥ B → PROSSEGUIR
- Nota a11y C → ajustes recomendados, prosseguir se user aprovar
- Nota a11y D/F → BLOQUEAR — corrigir antes de release

**Não executar:** features sem UI, backend-only, refactoring de infra.

## Gate 4: Closure (dentro de `feature-workflow` e `bug-workflow`)

**Quando:** após implementação, review, integration e validation. Em features, após Final Validator. Em bugs, após Impact Reviewer e lentes opcionais.

**Como:**
1. Invocar skills `testing-strategy` e `agent-docs`
2. Inspecionar diff final + repository surfaces tocados
3. Verificar:
   - Test changes relevantes presentes (unit/integration/E2E/smoke conforme stack family)
   - Doc changes relevantes presentes (README, runbooks, API docs, troubleshooting, env, ADRs, `docs/testing-strategy.md`, `docs/documentation-standards.md`)
4. Se faltam, adicionar antes de declarar conclusão
5. Após edits de closure, rerun das checks afetadas para refresh de evidência

**Regra de bloqueio:**
- **Diff inclui test changes + doc changes relevantes** → PROSSEGUIR para verification + finishing
- **Faltam test changes OU doc changes relevantes** → BLOQUEAR — adicionar e refresh evidência
- **Closing stage expõe gap real de implementação** (test ou doc revela bug, scope errado, root cause errada) → reentrar no gate mais raso que pode resolver, NÃO mascarar com test-only ou doc-only

**Output:** `CLOSURE` handoff em ambos os workflows.

## Gate 5: Performance (dentro de `feature-workflow`, condicional)

**Quando:** após Gate 4 (Closure), antes de verification, em features que tocam endpoints quentes, queries DB de hot path, loops em produção, ou outras superfícies sensíveis a latência.

**Como:**
1. Identificar endpoints/queries/superfícies afetadas
2. **Feature nova (sem baseline):** registrar baseline de p95/p99 inicial via ferramenta de benchmark (k6, autocannon, vegeta, ou equivalente); serve como referência futura
3. **Modificação (com baseline anterior):** medir p95/p99 atual e comparar com baseline
4. Reportar regressão percentual em p95 de endpoint quente

**Regra de bloqueio:**
- **Modificação com regressão > 10% em p95** → BLOQUEAR — investigar e corrigir
- **Modificação com regressão 5-10% em p95** → REVISAR — anotar e decidir com user
- **Modificação sem regressão ou com melhoria** → PROSSEGUIR
- **Feature nova sem baseline anterior** → registrar baseline novo, NÃO bloqueia

**Não executar:** mudanças em código frio (admin pages, settings, batch jobs eventuais), refactoring sem mudança de path crítico, doc-only changes.

## Ordem Canônica dentro dos Workflows

```
feature-workflow:
  intake → Gate 0 → [Gate 0b] → [research] → plan → Gate 1 → aprovação
    → implementação (TDD, worktree) → Test Engineer (testes automatizados)
    → Gate 2 → Gate 2b → [Gate 2c] → [concurrency lens]
    → Gate 3 (QA funcional) → [Gate 3b] → [Gate 3c]
    → Final Validator → Gate 4 (Closure) → [Gate 5 Performance]
    → verification → finishing

bug-workflow:
  intake (severidade critica/alta/media/baixa) → [Communication inicia no intake se sev critica/alta, em paralelo] → [Mitigation primeiro se modo incidente: erro em produção com impacto ativo] → Detective → [triagem TP/FP inline se root cause security-related] → Bug Fixer → Impact Reviewer
    + lentes opcionais (Gate 2, 2b, 2c, 3, performance) conforme scope do fix
    + [Postmortem (sev critica/alta)]
    → Gate 4 (Closure) → verification → finishing
```

## Reentry Rules (resumo)

- Gate 0 REJECT → voltar ao usuário, não codificar
- Gate 1 CRITICAL → refazer plano
- Gate 2/2b/2c/3/3b falha → smallest slice que corrige o finding
- Final Validator REJECT → reentrar no gate apontado
