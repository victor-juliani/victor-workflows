# Orchestration Layer — victor-workflows

> **O que é este documento.** A camada de inteligência que faz os workflows deste pacote
> dispararem na hora certa, encadearem na ordem certa e bloquearem nos limites certos. As skills
> já se auto-disparam pelas próprias `description:` e já declaram seu tier de modelo na
> frontmatter — este doc é o **reforço de orquestração**: roteamento entre workflows, gates,
> overrides e regras de prioridade que não vivem dentro de nenhuma skill isolada.
>
> **Para um agente Claude Code.** Leia este arquivo e **replique o bloco no fim
> ([Bloco para o CLAUDE.md](#bloco-para-o-claudemd)) dentro do `CLAUDE.md`** do ambiente onde o
> pacote foi instalado — integrando, sem sobrescrever conteúdo existente. O resto do documento é
> a referência que explica esse bloco. Instalação completa do pacote: ver [`README.md`](./README.md).

---

## 1. Pontos de entrada (slash commands)

| Comando | Skill | Quando usar |
|---------|-------|-------------|
| `/init` | `init` | Primeiro contato com um repositório OU bootstrap de repo novo — x-ray inicial, handbooks de agente, `docs/` canônicos, testing-strategy, documentation-standards, `.gitignore`, templates de issue/PR, scaffolding de commit. Deixa o repo pronto para os outros workflows. |
| `/discovery` | `discovery-workflow` | Pedido inicial cru, ideia ou problema sem requisitos/issues definidos. Triagem (defeito → `/bug`, feature pronta → `/feature`, trivial → executa, fora de escopo → porta própria) → problem framing → outcomes → requisitos → risks → solution shape → roadmap split em issues priorizadas. Porta de entrada universal. |
| `/feature` | `feature-workflow` | Nova feature, enhancement substancial ou refactor com escopo — pipeline gated (Product Review → Plan → Implementação → Tests → Review → Integration → Validation → Closure). Modos: `lean-delivery`, `robust-delivery`, `spike`, rota `refactor`. |
| `/bug` | `bug-workflow` | Bug report, regressão, issue, ou erro em produção. Detective → Bug Fixer → Impact Reviewer → Closure. Modo incidente (impacto ativo em prod): mitigação ANTES da investigação, communication + postmortem obrigatórios. |
| `/xray` | `app-xray` | Auditoria de uma aplicação **inteira** (site, API, CLI, desktop, MCP server) — bugs, funcionalidade quebrada, regras de negócio faltando, segurança. Read-only: encontra e roteia para `/bug`/`/discovery`/backlog, nunca conserta no lugar. |
| `/release` | `release-workflow` | Cortar uma release versionada após o merge — higiene git/remoto, readiness pass, semver bump, changelog, tag/publish, deploy condicional. Agnóstico de ferramenta. |

**Invocar um workflow é permissão explícita para despachar subagentes** nas funções que ele define.

Divisão de papéis:

```
/init       → bootstrap técnico do REPO (uma vez por repo)
/discovery  → pedido cru → framing de produto/feature → issues priorizadas
/feature    → entrega de UMA issue, com gates
/bug        → resolução de UM defeito
/xray       → auditoria do app inteiro → roteia achados para os acima
/release    → corta a versão depois do merge
```

`/discovery` não toca em git strategy — isso é território de `/init` (Stage 0b do discovery bloqueia se
`docs/engineering-workflow.md` não existir, pedindo `/init` antes).

---

## 2. Skills auxiliares — invocação automática

Disparar automaticamente ao detectar o domínio, ou quando o workflow pedir. O tier de modelo já está
declarado na frontmatter de cada skill (`metadata.model`); a coluna abaixo é informativa.

| Skill | Modelo | Gatilho |
|-------|--------|---------|
| `product-review` | Opus | Gate 0 do feature-workflow — problem fit, escopo, valor |
| `architect-review` | Opus | Decisão arquitetural, novo serviço, mudança estrutural, trade-offs |
| `plan-critic` | Opus | Gate 1 — audita o plano antes de implementar (bloqueante em CRITICAL) |
| `local-code-review` | Opus | Gate 2 — review multiangular do diff antes do commit/PR |
| `whitebox-pentest` | Opus | Gate 2c — auth, sessões, upload, pagamento, dados sensíveis, LLM. Inclui triagem TP/FP inline (§3.3) |
| `blackbox-pentest` | Opus | Pentest sem acesso ao código (sistema rodando) |
| `qa-engineer` | Opus | Gate 3 — QA funcional quando há interface/endpoints interativos |
| `frontend-auditor` | Opus | Gate 3b — auditoria visual após implementação de UI |
| `frontend-design` | inherit | Criação/estilização de UI — lê `docs/DESIGN.md` como primeira ação |
| `design-discovery` | inherit | Pré-design — entrevista references e produz `docs/DESIGN.md`. Soft gate antes de `frontend-design` |
| `production-readiness` | Opus | Prontidão para produção — MVP pronto, pré-lançamento |
| `padronizacao-de-codigo` | Opus | Onboarding em codebase, pré-refactor, auditar convenções |
| `testing-strategy` | inherit | Classificar stack family, decidir suites/smoke — em `init`, plano de feature, closure |
| `agent-docs` | inherit | Mapear docs canônicos que um diff deve mudar — escopo de PR |
| `atualizar-docs` | inherit | Manutenção repo-wide de docs + memória — escopo de repositório (user-invocable) |
| `release-workflow` | inherit | Cortar release versionada (também `/release`) |

---

## 3. Subagentes disponíveis

Despachados via `Agent` tool (processo separado), não como skills.

| Subagente | Uso |
|-----------|-----|
| `feature-mapper` | Engenharia reversa de uma feature/módulo — stack, data flows, integration points, dívida |
| `integration-checker` | Wiring cross-module — export/import, rotas, auth/middleware, env vars, contratos (Gate 2b) |
| `concurrency-analyst` | Race conditions, deadlocks, isolation de transação, idempotência |
| `chaos-engineer` | Falhas, cascatas, timeouts, esgotamento de recurso — resiliência |
| `data-analyst` | Dashboards, KPIs, baseline numérico, A/B tests |
| `legal-compliance-checker` | LGPD/GDPR/HIPAA, contratos, multi-jurisdição |
| `sprint-prioritizer` | Priorização RICE com sequência dependency-aware (Stage 6 do discovery) |
| `deep-researcher` | Pesquisa web extensiva com mínimo de fontes autoritativas |

### Skill vs subagente — quando usar cada

- **Skill** → contexto PRINCIPAL. Orientação metodológica para a tarefa atual.
- **Subagente** → processo SEPARADO. Trabalho independente ou paralelizável.
- Na dúvida: orientação + contexto do projeto → Skill. Execução isolada → Subagente.

---

## 4. Pipeline de gates do `/feature`

```
/feature
  ↳ Gate 0:  product-review                         (problem fit / escopo)
  ↳ Gate 0b: architect-review                        (se arquitetura significativa)
  ↳ plano:   testing-strategy + agent-docs           (test plan + doc plan no plano)
  ↳ Gate 1:  plan-critic                             (audita o plano — BLOQUEANTE)
  ↳ implementação (TDD, worktree em <repo>/.worktrees/)
      ↳ Gate 2:  local-code-review                   (review do diff)
      ↳ Gate 2b: integration-checker                 (wiring cross-module)
      ↳ Gate 2c: whitebox-pentest                    (se auth/dados/LLM) + triagem TP/FP inline
      ↳ Gate 3:  qa-engineer                         (se interface)
      ↳ Gate 3b: frontend-auditor                    (se UI)
      ↳ Gate 3c: a11y                                (se UI pública — via frontend-auditor)
      ↳ Gate 4 (Closure): testing-strategy + agent-docs  (diff final deve ter test + doc changes)
      ↳ Gate 5:  performance baseline                (se hot path)
      ↳ superpowers:verification-before-completion
      ↳ superpowers:finishing-a-development-branch
```

### Regras de bloqueio (resumo — detalhe em `docs/quality-gates.md`)

| Gate | Bloqueia quando |
|------|-----------------|
| Gate 0 (product-review) | média < 3.0 → REPENSAR |
| Gate 0b (architect-review) | 1+ finding CRITICAL → BLOQUEAR |
| Gate 1 (plan-critic) | 1+ CRITICAL → BLOQUEAR (após 3 rodadas com CRITICAL, parar e devolver ao usuário) |
| Gate 2 (local-code-review) | finding critical (score ≥ 80) → corrigir antes do commit |
| Gate 2b (integration-checker) | CRITICALs de wiring → corrigir antes do QA |
| Gate 2c (whitebox-pentest) | vulnerabilidade TRUE POSITIVE com CVSS ≥ 7.0 → corrigir. **Triagem TP/FP é inline na própria skill (§3.3)**: claim restatement → data-flow → prova de exploitabilidade → veredito. Só TRUE POSITIVE conta para o gate |
| Gate 3 (qa-engineer) | health score < 6.5 → BLOQUEAR |
| Gate 3b (frontend-auditor) | nota D/F → REVISÃO NECESSÁRIA |
| Gate 3c (a11y) | nota a11y D/F → BLOQUEAR |
| Gate 4 (Closure) | ausência de test changes OU doc changes relevantes → BLOQUEAR |
| Gate 5 (performance) | regressão > 10% em p95 no hot path → BLOQUEAR; 5–10% → REVISAR |

O `/bug` reusa as lentes onde fazem sentido (local-code-review, integration-checker, qa-engineer,
whitebox-pentest, performance) como hardening opcional, mais a triagem TP/FP inline quando a root
cause é security-related.

---

## 5. Overrides

- **Code review:** quando `superpowers:requesting-code-review` seria disparado, usar
  `local-code-review` no lugar (Gate 2 — 5 ângulos paralelos + scoring).
- **Triagem de segurança:** a verificação de falso-positivo de achados HIGH/CRITICAL é **inline no
  `whitebox-pentest` (§3.3)** — não depende de plugin externo. Só TRUE POSITIVE conta para bloqueio.
- **Soft gate visual:** em qualquer fluxo que crie/modifique UI, `frontend-design` lê
  `docs/DESIGN.md` como primeira ação; se ausente, emite soft warning sugerindo `design-discovery`
  antes (não bloqueia, mas sem intenção visual declarada a UI tende a ficar genérica).
- **Ordem canônica de UI:** `superpowers:brainstorming` (O QUE) → `product-review` →
  `design-discovery` (COMO PARECE) → `frontend-design` → `frontend-auditor`.

---

## 6. Regras de prioridade (invioláveis)

1. **Workflows primeiro** — `/discovery`, `/feature` ou `/bug` como ponto de entrada para trabalho não trivial.
2. **Processo antes de código** — brainstorming ou systematic-debugging antes de implementar.
3. **Produto antes de arquitetura** — `product-review` (Gate 0) antes de `architect-review` (Gate 0b).
4. **Verificação SEMPRE antes de concluir** — testes e lint passando antes de declarar sucesso.
5. **Nunca pular etapas** — não commitar sem verificar, não mergear sem review.

---

## 7. Dependências e integrações

### Obrigatória
- **Plugin `superpowers`** — os workflows chamam estas skills dele:
  `brainstorming`, `writing-plans`, `test-driven-development`, `using-git-worktrees`,
  `verification-before-completion`, `dispatching-parallel-agents`,
  `finishing-a-development-branch`, `systematic-debugging`.
  Sem ele, `/feature` e `/bug` perdem disciplina de TDD, worktree e verificação.

### Opcionais (fallback gracioso embutido)
- **`agent-browser`** (npm, vercel-labs) — ferramenta primária de screenshot/interação visual de UI
  em `design-discovery` e `frontend-auditor`. **Auto-instala se ausente**
  (`npm install -g agent-browser && agent-browser install`). Fallback: Playwright MCP; se nenhum,
  screenshots manuais.
- **`code-review-graph`** (MCP + CLI) — pré-scan estrutural (risk score, test gaps, affected flows,
  impact radius). Consumido por vários gates e subagentes. **Nunca falhar por ausência**: sem grafo,
  todos os fluxos seguem funcionais, só perdem precisão estrutural. Detecção padrão: MCP → CLI → pular.

---

## Bloco para o CLAUDE.md

> Integre o trecho abaixo no `CLAUDE.md` do ambiente (global `~/.claude/CLAUDE.md` ou do projeto).
> Não sobrescreva conteúdo existente — anexe como uma seção.

```markdown
## Workflows (victor-workflows pack)

Pontos de entrada para trabalho não trivial. Invocar um workflow é permissão para despachar subagentes.

| Slash | Skill | Quando |
|-------|-------|--------|
| `/init` | init | Primeiro contato / bootstrap de repo (docs canônicos, templates, .gitignore) |
| `/discovery` | discovery-workflow | Pedido cru → framing → requisitos → risks → issues priorizadas |
| `/feature` | feature-workflow | Feature/enhancement/refactor com gates (Product → Plan → Impl → Test → Review → Integration → Validation → Closure) |
| `/bug` | bug-workflow | Defeito/regressão/incidente (Detective → Fixer → Impact → Closure) |
| `/xray` | app-xray | Auditoria read-only do app inteiro → roteia achados |
| `/release` | release-workflow | Corta release versionada após o merge |

### Regras de prioridade
1. Workflows primeiro para trabalho não trivial.  2. Processo antes de código (brainstorming/systematic-debugging).
3. Produto antes de arquitetura (product-review antes de architect-review).  4. Verificação sempre antes de concluir.
5. Nunca pular etapas.

### Gates do /feature (bloqueios em docs/quality-gates.md)
Gate 0 product-review (<3.0 repensar) → Gate 0b architect-review (CRITICAL bloqueia) → plano (testing-strategy + agent-docs)
→ Gate 1 plan-critic (CRITICAL bloqueia) → impl (TDD, worktree em <repo>/.worktrees/) → Gate 2 local-code-review
→ Gate 2b integration-checker → Gate 2c whitebox-pentest (TP/FP inline; CVSS≥7.0 TP bloqueia) → Gate 3 qa-engineer (<6.5 bloqueia)
→ Gate 3b frontend-auditor (D/F revisa) → Gate 3c a11y (D/F bloqueia) → Gate 4 Closure (sem test+doc changes bloqueia)
→ Gate 5 performance (>10% p95 bloqueia) → verification-before-completion → finishing-a-development-branch.

### Overrides
- `superpowers:requesting-code-review` → usar `local-code-review` (Gate 2).
- Triagem de falso-positivo de segurança é inline no `whitebox-pentest` §3.3 (só TRUE POSITIVE bloqueia).
- UI: `frontend-design` lê `docs/DESIGN.md` primeiro; ausente → sugerir `design-discovery`. Ordem: brainstorming → product-review → design-discovery → frontend-design → frontend-auditor.

### Dependências
- Obrigatória: plugin `superpowers`.
- Opcionais (fallback gracioso): `agent-browser` (UI screenshots, auto-instala), `code-review-graph` (pré-scan estrutural).
```
