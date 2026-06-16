---
name: local-code-review
description: Use when reviewing code changes locally before merge — runs on `git diff` (no PR needed). Multi-agent local code review com 5 Sonnet agents paralelos em ângulos distintos + Haiku confidence scoring. Compara contra plan/requirements, checa bugs, arquitetura, edge cases e histórico. Substitui `superpowers:requesting-code-review` como Gate 2 do feature-workflow. Dispare após a implementação e o Test Engineer (testes automatizados passando), antes de commit/PR — o QA funcional (qa-engineer) roda depois, como Gate 3.
metadata:
  model: opus
---

# Local Code Review — Gate 2 (Multi-Agent, Sem PR)

## Overview

Code review local multi-ângulo com scoring de confiança. Opera sobre `git diff` sem necessidade de PR. Substitui `superpowers:requesting-code-review` como Gate 2 no workflow de quality gates.

A review verifica 5 ângulos complementares:
1. O que foi pedido foi implementado? (plan/requirements alignment)
2. O código tem bugs? (bug & security scan)
3. O código segue os padrões do projeto? (arquitetura & convenções)
4. Os edge cases estão cobertos? (robustez)
5. O histórico sugere problemas? (regressões & hotspots)

**Announce:** "Executando local-code-review: 5 agentes paralelos + scoring de confiança no diff local."

## When to Execute

**Mandatory (Gate 2):**
- Após completar implementação de qualquer feature ou bugfix significativo
- Antes de integration-checker (Gate 2b)
- Antes de commit final / merge

**Not needed:**
- Mudanças triviais (typo, comentário)
- Arquivos de configuração simples

## Inputs Necessários

Antes de executar, coletar:

1. **O que foi implementado** — descrição breve (1-3 frases) do que mudou e por quê
2. **Referência ao plano/spec/requisitos** — caminho do arquivo de plano, spec, ou descrição dos requisitos que motivaram a mudança. Se não existir plano formal, usar a descrição do que o usuário pediu (extrair da conversa).

Estes inputs são OBRIGATÓRIOS. Se não houver plano escrito, a descrição dos requisitos do usuário serve como referência.

## How to Execute

### Step 1 — Preparação

1. Identificar a branch base (main, master, ou develop):
```bash
git merge-base HEAD main 2>/dev/null || git merge-base HEAD master 2>/dev/null || git merge-base HEAD develop 2>/dev/null
```

**Fallback para branches:** Se `main`, `master` ou `develop` não existirem, perguntar ao usuário qual é a branch base. Se nenhuma branch base for identificável, usar `git log --oneline -20` para contexto e revisar os arquivos modificados diretamente com `git diff HEAD~N`.

2. Obter o diff completo:
```bash
git diff BASE_SHA...HEAD
```

3. Obter lista de arquivos modificados:
```bash
git diff --name-only BASE_SHA...HEAD
```

4. Obter o SHA completo do HEAD:
```bash
git rev-parse HEAD
```

### Step 1.5 — Knowledge Graph Pre-Scan (opcional, se disponível)

Se o projeto tem um knowledge graph indexado (ex: `code-review-graph`), use-o para identificar **funções de alto risco** e **test gaps** ANTES de despachar os agentes. Isso transforma blast-radius de trabalho discursivo em fato determinístico (~1-2s) e dá aos agentes uma lista priorizada para focar.

**Detecção (na ordem):**

1. **MCP tool disponível?** Se `mcp__code-review-graph__detect_changes_tool` (ou nome equivalente do MCP server) estiver registrado, usar via Skill/MCP.
2. **CLI disponível + grafo construído?** Verificar se `.code-review-graph/graph.db` existe no repo E se `code-review-graph` está no `$PATH`:
   ```bash
   test -f .code-review-graph/graph.db && command -v code-review-graph >/dev/null
   ```
3. **Nenhum dos dois:** pular Step 1.5 e prosseguir para Step 2 sem o contexto do grafo. NÃO falhar — o review segue funcional sem grafo (fallback gracioso).

**Execução (se detectado):**

```bash
code-review-graph update          # incremental, 2-3s
code-review-graph detect-changes --base BASE_SHA > /tmp/crg-report.json
```

Do output, extrair:

- **GRAPH_RISK_SCORE**: `risk_score` (0.0–1.0) — risk score geral do diff
- **GRAPH_HIGH_RISK_FUNCTIONS**: lista de `changed_functions` com `risk_score >= 0.65`, formato: `qualified_name (risk: X.XX, file:line_start)`
- **GRAPH_TEST_GAPS**: lista de funções sem cobertura de teste reportadas pelo grafo
- **GRAPH_AFFECTED_FLOWS**: flows/entry-points impactados (rotas, jobs, handlers)

Esses 4 valores ficam disponíveis para os agentes do Step 3 e para o relatório do Step 6. Se o grafo não estiver disponível, todos ficam como `null` / "não disponível" e os agentes operam só com o diff.

**Importante:** o grafo NÃO substitui os agentes. Ele apenas dá um seed determinístico que os agentes #2 e #4 usam para priorizar análise.

### Step 2 — Coletar Contexto

Em paralelo (agentes Haiku):

**2a. Encontrar CLAUDE.md files relevantes:**
- `CLAUDE.md` na raiz do projeto (se existir)
- `CLAUDE.md` em cada diretório que contém arquivos modificados

**2b. Ler plano/spec/requisitos:**
- Se foi fornecido caminho de arquivo, ler o conteúdo
- Se foi fornecida descrição textual, usar como está

**2c. Produzir resumo das mudanças:**
- Ler o diff e produzir resumo de 3-5 linhas do que mudou e por quê

### Step 3 — Review Multi-Ângulo (5 Agentes Sonnet em Paralelo)

Despachar 5 agentes Sonnet em paralelo via Agent tool (model: sonnet). Cada agente recebe:
- O diff completo (ou arquivos relevantes)
- O resumo das mudanças (Step 2c)
- Contexto adicional específico do ângulo

Cada agente retorna:
- **Strengths**: o que ficou bem feito (1-3 pontos, específicos com arquivo:linha)
- **Issues**: lista de problemas encontrados com descrição e razão do flag

---

**Agente #1 — Requirements Alignment**

O agente mais importante. Verifica se o que foi construído corresponde ao que foi pedido.

```
Você está revisando código contra os requisitos que motivaram a mudança.

## Requisitos / Plano
{PLAN_OR_REQUIREMENTS}
(Se a seção acima estiver vazia — não houve plano formal — use a descrição do usuário em "O que foi implementado" como referência de requisitos. Nunca pule a verificação.)

## O que foi implementado
{DESCRIPTION}

## Arquivos modificados
{CHANGED_FILES}

Leia os arquivos modificados e compare contra os requisitos/plano acima.

Verifique:
1. COMPLETUDE — Todos os requisitos foram implementados? Liste cada requisito e se está coberto.
2. FIDELIDADE — A implementação corresponde ao que foi especificado? Há desvios?
3. SCOPE CREEP — Foi implementado algo que NÃO foi pedido? (extras não solicitados)
4. OMISSÕES — Há requisitos implícitos óbvios que foram ignorados?

Para cada desvio encontrado, avalie se é:
- Problema real (algo faltando ou errado)
- Melhoria justificada (desvio positivo que faz sentido)

Retorne:
- Strengths: o que foi bem implementado em relação aos requisitos
- Issues: desvios problemáticos com arquivo:linha, o que falta, e severidade (minor/major/critical)
```

**Agente #2 — Bug & Security Scanner**

```
Leia as mudanças nos arquivos: {CHANGED_FILES}

Funções de alto risco priorizadas pelo knowledge graph (se disponível): {GRAPH_HIGH_RISK_FUNCTIONS}
Se a lista acima existir, escaneie essas funções PRIMEIRO — elas têm risk_score >= 0.65 segundo análise estrutural (caller count, fan-out, blast radius).

Faça um scan focado APENAS nas linhas modificadas e seu contexto imediato.
Foque em bugs REAIS — ignore nitpicks e issues estilísticos.
Ignore falsos positivos prováveis.

Procure por:
- Lógica invertida (off-by-one, condições negadas errado)
- Null/undefined não tratado onde vai crashar
- Race conditions óbvias
- SQL injection, XSS, command injection
- Recursos abertos sem close (files, connections)
- Erros de tipo óbvios (string onde espera number)
- Loops infinitos ou recursão sem base case
- Dados sensíveis expostos (tokens, senhas, PII em logs)

Retorne:
- Strengths: padrões de segurança ou robustez bem aplicados
- Issues: apenas bugs com alta probabilidade de serem reais, com arquivo:linha e severidade
```

**Agente #3 — Arquitetura & Convenções**

```
Leia os seguintes CLAUDE.md files: {CLAUDE_MD_FILES}
Depois leia as mudanças nos arquivos: {CHANGED_FILES}
Leia também os arquivos COMPLETOS (não só o diff) para entender o contexto.

Verifique:

1. CONVENÇÕES DO PROJETO (via CLAUDE.md):
   - As mudanças seguem os padrões documentados?
   - Cite o texto exato do CLAUDE.md se houver violação

2. ARQUITETURA:
   - Separação de camadas está correta? (ex: lógica de negócio em lib/, não em componentes)
   - Acoplamento adequado? Dependências na direção certa?
   - Naming conventions consistentes com o resto do codebase?

3. COMENTÁRIOS & DOCUMENTAÇÃO INLINE:
   - As mudanças violam instruções em comentários existentes? (ex: "do not modify", "must be called before X")
   - TODOs/FIXMEs foram removidos sem resolver o problema?
   - Documentação inline foi invalidada sem ser atualizada?

Retorne:
- Strengths: decisões arquiteturais ou de convenção bem aplicadas
- Issues: violações com arquivo:linha, qual convenção/padrão foi violado, e severidade
```

**Agente #4 — Edge Cases & Robustez**

```
Leia os arquivos COMPLETOS (não só diff) de: {CHANGED_FILES}

Funções marcadas como test gap pelo knowledge graph (se disponível): {GRAPH_TEST_GAPS}
Flows/rotas impactadas pelo grafo (se disponível): {GRAPH_AFFECTED_FLOWS}
Se essas listas existirem, foque a análise de cobertura e robustez nessas funções/fluxos — o grafo confirmou que não têm teste e que estão no caminho de execução afetado pelo diff.

Analise a lógica modificada com foco em robustez:

1. EDGE CASES:
   - Listas vazias, strings vazias, zero, null/undefined
   - Primeiro e último elemento (boundary conditions)
   - Valores negativos, muito grandes, ou inesperados
   - Estado vazio (primeira vez que usuário usa a feature)

2. ERROR HANDLING:
   - Erros de rede/IO são tratados?
   - Promises têm catch ou try/catch?
   - Erros são silenciados sem razão?
   - Mensagens de erro são úteis para o usuário?

3. CONCORRÊNCIA & ESTADO:
   - Chamadas async podem gerar estado inconsistente?
   - UI pode ficar em estado impossível? (loading + error ao mesmo tempo)
   - Operações que deveriam ser atômicas são atômicas?

4. TESTES (se arquivos de teste foram modificados ou existem para o código):
   - Os testes cobrem os edge cases acima?
   - Os testes testam lógica real (não mocks triviais)?

Retorne:
- Strengths: edge cases bem tratados, error handling robusto
- Issues: cenários não cobertos com arquivo:linha, descrição do cenário, e severidade
```

**Agente #5 — Regression & History Context**

```
Para cada arquivo em {CHANGED_FILES}:
1. Leia o git blame das linhas modificadas: git blame -L START,END FILE
2. Leia o histórico recente: git log --oneline -10 -- FILE

Identifique:
- Padrões que estavam no código antes e foram removidos — por que existiam? A remoção é segura?
- Código que foi revertido e re-introduzido (regressions cíclicas)
- Áreas com muitos commits recentes (hot spots — indicam instabilidade)
- Convenções estabelecidas no histórico que as novas mudanças violam
- Bugs corrigidos anteriormente que podem estar sendo re-introduzidos

Retorne:
- Strengths: mudanças que melhoram áreas problemáticas do histórico
- Issues: riscos de regressão com arquivo:linha, contexto histórico que justifica a preocupação, e severidade
```

---

### Step 4 — Scoring de Confiança

Para CADA issue encontrada no Step 3, despachar um agente Haiku que recebe:
- O diff relevante (trecho do arquivo com a issue)
- A descrição da issue
- A lista de CLAUDE.md files
- O plano/requisitos (resumo)

O agente deve pontuar a issue de 0-100 usando esta rubrica EXATA:

```
0: Não confiante. Falso positivo que não resiste a escrutínio leve, ou é um problema pré-existente.

25: Parcialmente confiante. Pode ser real, mas pode ser falso positivo. O agente não conseguiu verificar. Se é issue estilístico, não está explicitamente no CLAUDE.md ou requisitos.

50: Moderadamente confiante. O agente verificou que é real, mas pode ser nitpick ou raro na prática. Não é muito importante relativo ao resto do diff.

75: Altamente confiante. O agente verificou duas vezes e confirmou que provavelmente é real e será encontrado na prática. A abordagem atual é insuficiente. A issue é muito importante, está diretamente mencionada nos requisitos/CLAUDE.md, ou tem evidência no histórico git.

100: Absolutamente certo. O agente verificou e confirmou que é definitivamente real e frequente na prática. A evidência confirma diretamente. Requisito explicitamente não atendido, bug demonstrável, ou regressão com histórico comprovado.
```

Para issues de Requirements Alignment, o agente DEVE verificar que o requisito citado realmente existe no plano/spec.
Para issues de Arquitetura & Convenções, o agente DEVE verificar que o CLAUDE.md realmente menciona aquilo.
Para issues de Regression, o agente DEVE verificar o histórico git citado.

### Step 5 — Filtragem

Filtrar todas as issues com score < 80.

### Step 6 — Relatório

Consolidar os Strengths de todos os agentes (deduplicar, manter os mais específicos).

Se houver issues com score >= 80:

```markdown
## Local Code Review

**Revisado:** {DESCRIPTION}
**Contra:** {PLAN_REFERENCE ou "requisitos da conversa"}
**Range:** {BASE_SHA}..{HEAD_SHA}
**Knowledge graph:** {usado | não disponível}
{Se usado:} **Risk score (grafo):** {GRAPH_RISK_SCORE} — {N} test gap(s), {M} função(ões) com risk >= 0.65

### Strengths
- [ponto forte específico com arquivo:linha]
- ...

### Issues (filtradas por confiança >= 80)

1. **[descrição breve]** (score: XX, ângulo: requirements|bug|arquitetura|edge-case|regression)
   - `arquivo:linha`
   - [explicação]
   - [como corrigir, se não óbvio]

2. ...

### Classificação
- **Critical** (bloqueia commit): [lista ou "nenhum"]
- **Important** (corrigir antes de prosseguir): [lista ou "nenhum"]
- **Minor** (anotar): [lista ou "nenhum"]

### Veredito

**Pronto para prosseguir?** [Sim / Sim, com ajustes / Não]

**Razão:** [Avaliação técnica em 1-2 frases]
```

Se não houver issues com score >= 80:

```markdown
## Local Code Review

**Revisado:** {DESCRIPTION}
**Contra:** {PLAN_REFERENCE ou "requisitos da conversa"}
**Range:** {BASE_SHA}..{HEAD_SHA}
**Knowledge graph:** {usado | não disponível}
{Se usado:} **Risk score (grafo):** {GRAPH_RISK_SCORE} — {N} test gap(s), {M} função(ões) com risk >= 0.65

### Strengths
- [ponto forte específico com arquivo:linha]
- ...

### Issues
Nenhuma issue encontrada com confiança >= 80. Verificados: requirements alignment, bugs, arquitetura & convenções, edge cases, regressões.

### Veredito

**Pronto para prosseguir?** Sim

**Razão:** [Avaliação técnica em 1-2 frases]
```

## Exemplos de Falsos Positivos (para Steps 3 e 4)

Issues que devem receber score BAIXO:
- Problemas pré-existentes (já estavam antes das mudanças)
- Algo que parece bug mas não é
- Nitpicks pedantes que um engenheiro sênior não flaggaria
- Issues que linter/typechecker/compilador pegaria (imports, tipos, formatação)
- Issues de qualidade geral (falta de testes, segurança genérica) a menos que explicitamente requerido nos requisitos ou CLAUDE.md
- Issues mencionadas no CLAUDE.md mas silenciadas no código (lint ignore, type: ignore)
- Mudanças de funcionalidade que são claramente intencionais e alinhadas com requisitos
- Issues reais mas em linhas que o usuário não modificou
- "Requisito não atendido" quando o requisito não existe no plano/spec citado

## Regra de Bloqueio

- **Issues Critical com score >= 80** → corrigir ANTES de commit/merge
- **Issues Important com score >= 80** → corrigir antes de prosseguir
- **Issues Minor** → anotar, corrigir quando conveniente
- **0 issues >= 80** → PROSSEGUIR para Gate 2b (integration-checker)

## Notas Importantes

- NÃO tente buildar, rodar testes, ou fazer typecheck — isso roda separadamente
- Use `git` para todo acesso ao diff e histórico
- Todos os agentes de review devem ser Sonnet (custo-eficiente)
- Todos os agentes de scoring devem ser Haiku (rápido e barato)
- O agente orquestrador (este skill) roda em Opus
- Se o plano/spec não foi fornecido, usar a descrição dos requisitos do usuário como referência — NUNCA pular o Agente #1
- **Knowledge graph é opcional**: Step 1.5 só roda se houver MCP ou CLI compatível detectado. Sem grafo, a review opera só com o diff (mais discursiva, mas funcional). O grafo NÃO substitui nenhum agente — só prioriza onde olhar.
- **Não invalide o grafo se estiver stale**: se `code-review-graph status` mostrar commit diferente do HEAD, rodar `code-review-graph update` antes de `detect-changes` (incremental, ~2-3s). Se update falhar, pular Step 1.5 graciosamente.
