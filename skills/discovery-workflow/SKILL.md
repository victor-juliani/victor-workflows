---
name: discovery-workflow
description: Orchestrate product/feature discovery before implementation — intake triage of a raw initial request, problem framing, requirements gathering, risk mapping, roadmap split into GitHub issues. Use when an idea, problem, or raw request exists but issues, requirements, and structure are not yet defined; Stage 0 triages and routes defects to bug-workflow and ready features to feature-workflow. Invoking discovery-workflow is explicit permission to dispatch subagents for these roles.
user-invocable: true
metadata:
  model: opus
---

# Discovery Workflow — Product/Feature Discovery Before Implementation

## Visão Geral

Orquestra a etapa **anterior** ao `/feature`: recebe um pedido inicial cru (ideia, problema, frase solta) e ajuda o usuário a refiná-lo até desembocar no workflow certo — `/feature` para features, `/bug` para defeitos. Quando o pedido exige discovery de verdade, entrega um Discovery Brief estruturado, com requisitos, risks, roadmap quebrado em issues priorizadas, e handoff explícito por tipo de issue.

**Anunciar:** "Iniciando discovery: [TÓPICO]"

## Divisão de Papéis com Outros Workflows

```
/init       → bootstrap técnico do REPO (uma vez por repo)
              git strategy, templates, docs canônicos, .gitignore
/discovery  → porta de entrada para pedido cru + framing de PRODUTO/FEATURE
              triagem (defeito → /bug, feature pronta → /feature),
              problema, requisitos, risks, roadmap split
/feature    → entrega de UMA issue (uma vez por entrega)
/bug        → resolução de UM bug específico
```

`/discovery` **não toca em git strategy** — esse é território de `/init`. Se `docs/engineering-workflow.md` não existir, o Stage 0b bloqueia e instrui o usuário a rodar `/init` primeiro (o Stage 0 de triagem roda antes e não depende de `/init`).

## Quando Usar

- Pedido inicial cru que ainda não se sabe se é bug, feature ou iniciativa — o Stage 0 triageia e roteia
- Ideia ou problema novo sem issues correspondentes no GitHub
- Feature substancial cujo escopo ainda é ambíguo
- Início de iniciativa com múltiplas features candidatas
- Pré-condição para `/feature` quando o input ainda é "quero fazer X" e não uma issue concreta

## Quando NÃO Usar

- Issue já existe e está bem definida → ir direto para `/feature`
- Bug específico → `/bug`
- Bootstrap de repo → `/init` primeiro
- Mudança de 1 arquivo que não muda comportamento de produto → não precisa de discovery

Invocar `/discovery` nesses casos **não é erro** — o Stage 0 roteia para a porta certa ou executa o trivial e encerra. Ir direto é só o caminho mais curto.

## Pré-requisitos

- Ideia ou problema (mesmo que vago) descrito pelo usuário
- Repo já passou pelo `/init` (verificado no Stage 0b; não se aplica quando o Stage 0 roteia para `/bug` ou `/feature`)
- Acesso ao código-fonte se discovery vai cobrir feature em codebase existente

## Modos de Invocação

| Modo | Stages | Quando usar |
|------|--------|-------------|
| **Full** | 0-7 (todos) | Problema ambíguo, múltiplas features candidatas, mudança estrutural envolvida |
| **Lite** | 0, 0b, 1, 3, 6, 7 | Problema claro, escopo pequeno (1-3 issues), sem decisão arquitetural |

O modo é decidido provisoriamente no Stage 0b e **confirmado após o Stage 1 (Problem Framing)** — antes do framing não dá para dimensionar o problema.

## Stages

### Stage 0 — Intake & Triage do Pedido Inicial

**Executor:** contexto principal (você mesmo)
**Objetivo:** capturar o pedido inicial cru e rotear para o workflow certo ANTES de investir em discovery. Roda antes de qualquer pré-check — um pedido que é bug não deve ser bloqueado por requisito de `/init`.

**Passos:**

1. **Registrar o pedido inicial verbatim** (frase do usuário, issue, mensagem) + fonte.
2. **Se a classificação for ambígua, refinar primeiro:** fazer 2-3 perguntas de clarificação antes de classificar. Refinar o pedido É o trabalho deste workflow — não adivinhar.
3. **Classificar e rotear:**
   - **Defeito** (comportamento esperado já definido está quebrado) → NÃO é discovery. Montar mini-dossier (expected/actual/evidências conhecidas) e rotear: "isso é um bug — invoque `/bug`", entregando o mini-dossier como seed do Intake do bug-workflow. Encerrar discovery.
   - **Feature já bem definida** (escopo claro, caberia numa issue hoje) → rotear direto: "isso já está pronto para `/feature`" com o resumo refinado. Encerrar discovery.
   - **Trivial** (mudança mecânica pequena que não muda comportamento de produto — typo, rename, bump de dependência, ajuste de config) → executar direto, sem workflow. Encerrar discovery.
   - **Fora de escopo de produto** (pergunta, análise, ou tarefa com porta própria — bootstrap → `/init`, auditoria completa → `/xray`, review de PR → `/code-review`, manutenção de docs → `atualizar-docs`, cortar release → `/release`) → responder direto ou indicar a porta certa. Encerrar discovery.
   - **Ideia/problema ambíguo, ou iniciativa multi-feature** → prosseguir discovery (caso normal).
   - **Misto** (iniciativa que contém defeitos E features) → prosseguir discovery; marcar os candidatos a bug para roteamento por tipo no Stage 7.

Com essas saídas, invocar `/discovery` por reflexo nunca é erro — no pior caso é redundante: o Stage 0 roteia ou executa e encerra sem pagar o custo dos stages seguintes.

**Output:** pedido inicial registrado + classificação (`defeito` | `feature-pronta` | `trivial` | `fora-de-escopo` | `discovery` | `misto`) + rota tomada.

### Stage 0b — Pré-check (BLOQUEANTE)

**Executor:** contexto principal (você mesmo)
**Objetivo:** validar pré-requisitos antes de iniciar o caminho de discovery (só roda quando o Stage 0 decidiu prosseguir).

**Checks:**
1. `docs/engineering-workflow.md` existe? Se não, BLOQUEAR e responder:
   > "Discovery requer que o repo tenha passado pelo `/init`. Rode `/init` primeiro para estabelecer git strategy, templates e docs canônicos. Depois retome o discovery."
2. Repo tem remote git? Se não, avisar mas continuar (discovery pode produzir artefatos locais).
3. Modo `full` ou `lite`: decisão **provisória** aqui, confirmada após o Stage 1 — antes do framing não dá para dimensionar o problema.

**Output:** decisão `proceder` ou `bloqueado`. Se proceder, registrar modo provisório.

### Stage 1 — Problem Framing

**Executor:** skill `superpowers:brainstorming` (invocada no contexto principal)
**Objetivo:** transformar ideia crua em problema bem-formado.

Usar brainstorming para responder:
- **DOR:** que problema concreto isso resolve?
- **Quem:** qual usuário/persona sente essa dor hoje?
- **Contexto:** quando, onde, por quê esse problema aparece?
- **Status quo:** como o usuário lida com isso hoje (workaround, ferramenta concorrente, ignora)?
- **Por que agora:** o que mudou que torna isso prioritário?

**Output:** seção "Problem Framing" do Discovery Brief, com 5 sub-tópicos acima preenchidos.

**Checkpoint:** apresentar framing ao usuário. Se DOR ainda não estiver clara após brainstorming, parar e perguntar antes de prosseguir. Confirmar (ou ajustar) o modo full/lite à luz do framing — é aqui que a decisão provisória do Stage 0b vira definitiva.

### Stage 2 — Outcomes & Metrics (skip em modo Lite)

**Executor:** contexto principal + agente `data-analyst` (Agent tool) se baseline numérico for necessário
**Objetivo:** definir como saber se a iniciativa funcionou.

**Inline (sempre):** definir 1-3 outcomes esperados em linguagem de negócio.

**Quantificar:**
- Se há métrica observável (conversão, latência, custo, retenção): **chamar `data-analyst`** para estabelecer baseline e propor target.
- Se a métrica é qualitativa (satisfação, percepção): aceitar e documentar como qualitativa.
- Se não há métrica: registrar explicitamente "sem métrica de sucesso definida — acompanhar via feedback ad-hoc".

**Output:** seção "Outcomes & Metrics" com tabela `outcome | métrica | baseline | target | horizonte`.

### Stage 3 — Requisitos

**Executor:** contexto principal
**Objetivo:** quebrar o problema em requisitos rastreáveis.

**Estrutura:**
- **Funcionais:** lista numerada do que o sistema deve fazer (verbo + sujeito + objeto)
- **Não-funcionais:** performance, segurança, acessibilidade, observabilidade, custos
- **Acceptance criteria** por requisito funcional crítico (formato `Dado / Quando / Então`)
- **Out-of-scope explícito:** o que decidimos NÃO fazer agora (e por quê)

**Output:** seção "Requisitos" do Discovery Brief.

**Checkpoint:** apresentar lista ao usuário. Pedir confirmação ou ajuste antes de prosseguir.

### Stage 4 — Risks & Constraints (skip em modo Lite)

**Executor:** contexto principal + agente `legal-compliance-checker` (Agent tool) se aplicável
**Objetivo:** mapear o que pode dar errado e o que limita a solução.

**Inline:**
- **Risks:** técnicos (dívida, escala), de execução (prazo, dependências), de produto (adoção, competição)
- **Constraints:** prazo, orçamento, time, plataforma, integrações fixas
- **Probabilidade × impacto** para cada risk (alta/média/baixa em cada eixo)

**Quando invocar `legal-compliance-checker`:**
- Feature lida com PII, pagamento, dados de saúde, dados de menores
- Feature opera em jurisdição com regulação específica (LGPD, GDPR, HIPAA)
- Feature envolve termo de uso, contrato, ou aceite

**Output:** seção "Risks & Constraints" com tabelas separadas e mitigation por risk de alta probabilidade.

### Stage 5 — Solution Shape (opcional, condicional)

**Executor:** skill `architect-review` (invocada no contexto principal)
**Objetivo:** explorar opções estruturais sem entrar em implementação.

**Quando executar:**
- Feature exige decisão arquitetural significativa (novo serviço, mudança de stack, migração, integração estrutural)
- Múltiplas opções tecnicamente viáveis com trade-offs relevantes
- Solo dev pode pular se a solução já é óbvia (ex: "adicionar campo ao formulário")

**Quando NÃO executar:**
- Solução é incremental e óbvia dada a stack atual
- Modo Lite

**Instruções para a skill:**
```
Invoque `architect-review` com este input:

Discovery Brief até Stage 4: [INSERIR RESUMO DE PROBLEMA, REQUISITOS, RISKS]

Aplique a rubrica completa CRITICAL/WARNING/NOTE explorando:
1. Quais são as 2-3 opções estruturais viáveis?
2. Trade-offs por opção (esforço, risco, escalabilidade, simplicidade)
3. Recomendação fundamentada
```

**Output:** seção "Solution Shape" com tabela comparativa de opções e recomendação.

**Checkpoint:** se houver CRITICAL findings sobre viabilidade, parar e discutir com usuário antes de Stage 6.

### Stage 6 — Roadmap Split

**Executor:** agente `sprint-prioritizer` (Agent tool)
**Objetivo:** quebrar o problema em features/issues priorizadas.

**Prompt para o agente:**
```
Você é o Sprint Prioritizer. Quebre este Discovery Brief em features/issues acionáveis.

Discovery Brief: [INSERIR RESUMO COMPLETO ATÉ STAGE 5]

Para cada feature candidata:
1. Título sugerido (verbo + objeto)
2. Acceptance criteria mínimos (1-3 bullets)
3. Tipo (feature | enhancement | spike | infra | bug — use `bug` para defeito existente descoberto durante o discovery)
4. Tamanho estimado (XS | S | M | L | XL)
5. Dependências (lista de outras features)
6. Prioridade via RICE com inputs declarados (Reach, Impact, Confidence, Effort) → Critical | High | Medium | Low, com justificativa

Ordene por: dependência primeiro, depois score RICE.
```

**Output:** seção "Roadmap Split" com lista numerada de features priorizadas.

**Checkpoint:** apresentar lista ao usuário. Permitir reordenação, remoção, ou agrupamento antes do Handoff.

### Stage 7 — Handoff

**Executor:** contexto principal (você mesmo, consolidando tudo)
**Objetivo:** materializar discovery em artefatos persistentes e preparar transição para `/feature`.

**Não delegar.** Consolidar pessoalmente para garantir coerência.

**Ações:**

1. **Criar `docs/discovery/<topic-slug>.md`** com Discovery Brief completo (template abaixo).

2. **Criar `docs/discovery/<topic-slug>-issues.md`** com skeleton de cada issue:
   ```markdown
   # Issues from Discovery: <topic>

   ## Issue 1: <título>

   **Type:** feature | enhancement | spike | infra | bug
   **Priority:** Critical | High | Medium | Low
   **Size:** XS | S | M | L | XL
   **Depends on:** [issues anteriores ou "nenhuma"]

   ### Context
   [link para discovery doc seção relevante]

   ### Acceptance Criteria
   - [ ] critério 1
   - [ ] critério 2

   ### Out of Scope
   - item não incluído nesta issue
   ```

3. **Perguntar ao usuário sobre criação no GitHub:**
   - "Quer que eu crie estas issues automaticamente via `gh issue create`?
     - **Sim, todas** — crio uma por uma com confirmação
     - **Sim, seleção** — você escolhe quais
     - **Não** — deixo só o skeleton em arquivo, você cria manualmente"

4. **Se usuário escolhe criar:**
   - Para cada issue confirmada, executar `gh issue create --title "..." --body "..."`
   - Adicionar number da issue criada no skeleton file
   - Reportar URLs das issues criadas

5. **Soft gate visual (se aplicável):** se o roadmap inclui features com UI significativa E o projeto não tem `docs/DESIGN.md`, recomendar rodar `design-discovery` antes do primeiro `/feature` de UI (mesma regra do Plan stage do feature-workflow — não bloqueia, mas sem intenção visual declarada a UI tende a ficar genérica).

6. **Comando sugerido para próximo passo, roteado por tipo:**
   - Issues tipo `feature` / `enhancement` / `infra` → "invoque: `/feature #<issue-number>`"
   - Issues tipo `spike` → "invoque: `/feature #<issue-number>` em modo spike" (experimento time-boxed; entregável é o doc de findings, código nunca mergeia)
   - Issues tipo `bug` (defeitos descobertos no discovery) → "invoque: `/bug #<issue-number>`"
   - Indicar qual issue iniciar primeiro conforme a ordenação do roadmap.

**Output:** report final com:
- Caminho do Discovery Brief
- Caminho do Issues Skeleton
- Lista de issues criadas no GitHub (se aplicável)
- Comando sugerido por tipo de issue (`/feature` ou `/bug`)
- Recomendação de `design-discovery`, quando o soft gate disparou

## Template do Discovery Brief

Salvar em `docs/discovery/<topic-slug>.md`:

```markdown
# Discovery Brief: <topic>

**Data:** YYYY-MM-DD
**Modo:** full | lite
**Status:** rascunho | aprovado | em-execução

---

## Problem Framing

**DOR:** [descrição clara da dor]
**Quem:** [persona/usuário afetado]
**Contexto:** [quando/onde/por que aparece]
**Status quo:** [como é resolvido hoje]
**Por que agora:** [trigger temporal]

## Outcomes & Metrics

| Outcome | Métrica | Baseline | Target | Horizonte |
|---------|---------|----------|--------|-----------|
| ... | ... | ... | ... | ... |

[se sem métrica: declarar explicitamente "sem métrica definida"]

## Requisitos

### Funcionais
1. ...
2. ...

### Não-Funcionais
- Performance: ...
- Segurança: ...
- Acessibilidade: ...
- Observabilidade: ...

### Acceptance Criteria (críticos)
- **REQ-X:** Dado [contexto], Quando [ação], Então [resultado esperado]

### Out of Scope
- ...

## Risks & Constraints

### Risks
| # | Risk | Probabilidade | Impacto | Mitigation |
|---|------|---------------|---------|------------|
| 1 | ... | A/M/B | A/M/B | ... |

### Constraints
- Prazo: ...
- Orçamento: ...
- Plataforma: ...

### Compliance (se aplicável)
[output do legal-compliance-checker, ou "N/A — sem dados regulados"]

## Solution Shape

[se executado Stage 5: tabela de opções + recomendação]
[se pulado: "Solução incremental óbvia dada a stack atual — sem decisão arquitetural"]

## Roadmap

| # | Feature | Tipo | Tamanho | Prioridade | Depende de | Status |
|---|---------|------|---------|------------|------------|--------|
| 1 | ... | feature | M | Critical | - | pendente |
| 2 | ... | enhancement | S | High | #1 | pendente |

## Histórico

- YYYY-MM-DD: discovery criado
```

## Regras de Execução

1. **Stage 0 roda antes de tudo.** Triagem e roteamento primeiro — pedido que é bug ou feature pronta sai do funil sem pagar o custo do discovery.
2. **Stage 0b é bloqueante.** Não prosseguir com discovery se `/init` não rodou.
3. **Checkpoint após cada stage com output user-facing.** Permitir ajuste antes do próximo stage.
4. **Brief vive em `docs/discovery/`** — não em raiz, não em `docs/` solto.
5. **Issue creation sempre confirma com usuário** — nunca cria automaticamente sem aprovação.
6. **Lite mode pula Stages 2, 4, 5** explicitamente. Não fingir que cobriu.
7. **Output do discovery é input do `/feature` e do `/bug`** — usar IDs de issue para handoff explícito, roteado por tipo.

## Sinergia com Outros Workflows

| Workflow | Relação |
|----------|---------|
| `/init` | Pré-requisito do caminho de discovery (Stage 0b valida `docs/engineering-workflow.md`) |
| `/feature` | Consumidor downstream (cada issue de feature do roadmap → uma execução de `/feature`); o Gate 0 (product-review) consome o Discovery Brief linkado na issue em vez de re-derivar do zero |
| `/bug` | Rota de saída do Stage 0 (pedido inicial que é defeito, com mini-dossier como seed) e consumidor de issues tipo `bug` do roadmap (Stage 7) |
| `design-discovery` | Recomendado no Stage 7 quando o roadmap tem UI significativa e o projeto não tem `docs/DESIGN.md` (soft gate) |
| `atualizar-docs` | Pode ser invocado pelo Stage 7 se discovery alterou scope público |

## Stop Conditions

Parar e devolver ao usuário em vez de forçar o pipeline quando:

- O usuário não consegue articular a DOR após ~3 rodadas de clarificação no Stage 1 → registrar o que se sabe e sugerir voltar quando houver um exemplo concreto da dor.
- O problema já está coberto por issues existentes → apontar as issues em vez de criar duplicatas.
- O pedido se revela puro defeito no meio do discovery → encerrar e rotear para `/bug` levando o contexto já coletado.
- O Stage 5 expõe CRITICAL de viabilidade sem mitigação plausível → parar e devolver a decisão ao usuário (a alternativa pode ser uma iniciativa de arquitetura separada).

## Output Contract

Ao finalizar, reportar:
- classificação do Stage 0 (defeito / feature-pronta / trivial / fora-de-escopo / discovery / misto) e rota tomada
- modo executado (full/lite)
- stages executados e pulados (com motivo)
- caminhos dos artefatos criados
- número de issues no roadmap (e quantas foram criadas no GitHub)
- comando sugerido para próximo passo
- pendências ou bloqueios identificados

## Comando de Ativação

Usuário pode iniciar com:
- `/discovery <topic>`
- "Quero fazer discovery de [topic]"
- "Levantar requisitos de [topic]"
- "Quebrar [iniciativa] em issues"

### Rationalizations to Reject

- "Já sei tudo, não preciso de discovery" → se já sabe, escreva 1 página de Brief você mesmo. Se levou mais de 30 min, era discovery disfarçado. Rode o workflow.
- "Vou começar a codar e a estrutura aparece" → discovery existe justamente para evitar refactor estrutural depois. Codar primeiro custa 3-10x mais para mudar de direção.
- "É só uma feature pequena" → modo Lite existe para isso (5 stages, ~30 min de execução). Use-o.
