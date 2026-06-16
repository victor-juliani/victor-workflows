---
name: qa-engineer
description: Systematic functional QA testing of features and pages — navigates,
  tests interactions, documents bugs with evidence, computes health score, and
  optionally auto-fixes. Fires AFTER code-review, BEFORE verification-before-completion.
metadata:
  model: opus
---

# QA Engineer — Teste Funcional Sistemático

## Visão Geral

Teste funcional proativo de features e páginas. Navega, clica, preenche, testa edge cases, documenta bugs com evidências, e computa um health score. Opcionalmente auto-corrige problemas encontrados.

**Anunciar:** "Executando qa-engineer: teste funcional sistemático de [ALVO]."

## Quando Executar

**Automático (workflow trigger):**
- APÓS `code-review` aprovar a implementação
- ANTES de `verification-before-completion`
- Quando a feature tem interface de usuário ou endpoints interativos

**Manual:**
- Quando o usuário pedir para testar uma feature
- Quando quer avaliar qualidade funcional de algo existente

**Não executar:**
- Mudanças puramente de infraestrutura sem interface
- Refactoring sem mudança de comportamento
- Quando não há como executar/acessar a feature (sem server, sem build)

## Modos de Execução

| Modo | Profundidade | Quando usar |
|------|-------------|-------------|
| **Quick** | Happy path + erros óbvios (~5 min) | Bugfix, mudança pontual |
| **Standard** | Todos os fluxos + edge cases (~15 min) | Feature nova, default |
| **Exhaustivo** | Standard + stress + acessibilidade + mobile (~30 min) | Pré-lançamento, feature crítica |

Perguntar ao usuário qual modo se não for óbvio. Default: **Standard**.

## Protocolo de Execução

### Fase 1 — Setup e Reconhecimento

1. **Identificar o alvo** — Qual feature/página/endpoint testar?
2. **Verificar pré-requisitos:**
   - A aplicação está rodando? Se não, tentar iniciar
   - Há dados de teste necessários? (seed, fixtures)
   - É preciso autenticação? (login, tokens)
3. **Mapear o escopo:**
   - Listar todas as páginas/endpoints da feature
   - Identificar fluxos principais (happy paths)
   - Identificar fluxos secundários (erros, edge cases)

### Fase 2 — Teste de Fluxos Principais

Para cada happy path:

1. **Executar o fluxo completo** — navegar, preencher, submeter, verificar resultado
2. **Documentar cada passo:**
   ```
   PASSO: [Descrição da ação]
   RESULTADO ESPERADO: [O que deveria acontecer]
   RESULTADO REAL: [O que aconteceu]
   STATUS: ✅ PASS | ❌ FAIL | ⚠️ WARN
   EVIDÊNCIA: [Screenshot ou resposta da API]
   ```
3. **Capturar screenshots** em pontos-chave (estado inicial, após ação, resultado final)

### Fase 3 — Teste de Validação e Erros

Para cada formulário/input:

| Teste | O que verificar |
|-------|----------------|
| **Campos vazios** | Submit sem preencher — mensagem de erro adequada? |
| **Dados inválidos** | Email sem @, número negativo, texto em campo numérico |
| **Limites** | Texto muito longo, número muito grande, arquivo muito pesado |
| **Caracteres especiais** | `<script>`, `' OR 1=1--`, emojis, unicode |
| **Formato** | Data inválida, telefone mal formatado, CPF/CNPJ |
| **Estado de erro** | A mensagem é clara? Aponta o campo correto? Persiste até corrigir? |
| **Recovery** | Após erro, os dados preenchidos são preservados? |

### Fase 4 — Teste de Estados

| Estado | O que verificar |
|--------|----------------|
| **Vazio** | Lista sem itens — mensagem adequada? CTA para criar? |
| **Um item** | Comportamento com dado mínimo |
| **Muitos itens** | Paginação? Scroll? Performance? |
| **Loading** | Indicador de carregamento visível? |
| **Erro de rede** | O que acontece se a API falhar? |
| **Sucesso** | Feedback claro após ação (toast, redirect, mensagem) |
| **Permissão** | O que aparece para usuário sem permissão? |

### Fase 5 — Teste de Navegação e Layout

| Teste | O que verificar |
|-------|----------------|
| **Links** | Todos os links funcionam? Apontam para o lugar certo? |
| **Botões** | Todos os botões fazem algo? Estados hover/active/disabled? |
| **Back button** | Voltar do browser preserva estado? |
| **Deep link** | Acessar URL direta funciona? (sem navegar pelo fluxo) |
| **Responsividade** | Layout funciona em mobile (375px), tablet (768px), desktop (1440px)? |
| **Overflow** | Texto longo quebra o layout? Tabelas com muitas colunas? |

### Fase 6 — Teste de Acessibilidade (modo Standard+)

| Teste | O que verificar |
|-------|----------------|
| **Contraste** | Texto legível sobre o fundo? (WCAG AA mínimo) |
| **Keyboard** | Toda interação funciona com Tab + Enter? |
| **Focus** | Indicador de foco visível? Ordem lógica? |
| **Labels** | Todos os inputs têm label associada? |
| **Alt text** | Imagens têm alt text descritivo? |
| **Screen reader** | Aria labels presentes onde necessário? |

### Fase 7 — Teste de Performance (modo Exhaustivo)

| Teste | O que verificar |
|-------|----------------|
| **Tempo de carga** | Página carrega em < 3s? |
| **Interação** | Ações respondem em < 200ms? |
| **Requests** | Quantas chamadas de API por página? N+1? |
| **Payload** | Respostas de API com dados desnecessários? |
| **Memória** | Vazamento após navegação repetida? |

### Fase 8 — Classificação e Health Score

Computar health score em 8 categorias:

| Categoria | Peso | Nota (0-10) | Critério |
|-----------|------|------------|---------|
| **Funcionalidade** | 25% | | Happy paths funcionam sem erro |
| **Validação** | 15% | | Inputs validados, erros claros |
| **Estados** | 15% | | Empty, loading, error, success tratados |
| **Navegação** | 10% | | Links, botões, deep links, back button |
| **Layout** | 10% | | Responsivo, sem overflow, consistente |
| **Acessibilidade** | 10% | | Keyboard, contrast, labels, focus |
| **Performance** | 10% | | Tempo de carga, responsividade |
| **Edge Cases** | 5% | | Caracteres especiais, limites, concorrência |

```
HEALTH SCORE = Σ (nota × peso)
```

| Score | Rating | Significado |
|-------|--------|------------|
| 9.0-10.0 | **A** | Pronto para produção |
| 8.0-8.9 | **B** | Pronto com ressalvas menores |
| 6.5-7.9 | **C** | Precisa de correções antes de lançar |
| 5.0-6.4 | **D** | Problemas significativos |
| < 5.0 | **F** | Não está pronto |

### Regra de Bloqueio (self-contained)

- **Score ≥ 8.0 (A/B)** → PROSSEGUIR para próximo gate
- **Score 6.5-7.9 (C)** → CORRIGIR bugs críticos encontrados, re-testar
- **Score < 6.5 (D/F)** → **BLOQUEAR** — problemas significativos impedem progressão

### Fase 9 — Auto-Fix (se habilitado)

**Modo com fix (quando o usuário/workflow autorizou correções):**

Para cada bug encontrado:
1. Classificar: **auto-fixável** (mecânico, sem ambiguidade) ou **precisa de decisão**
2. Se auto-fixável:
   - Corrigir o código
   - Re-testar o fluxo afetado
   - Documentar before/after
3. Se precisa de decisão:
   - Documentar o bug claramente
   - Sugerir opções de correção
   - Aguardar decisão do usuário

**Modo somente report (sem fix):**
- Apenas documentar todos os bugs encontrados
- Não modificar nenhum código

### Fase 10 — Relatório

```markdown
# Relatório QA: [FEATURE/PÁGINA]

**Data:** [data]
**Modo:** [Quick | Standard | Exhaustivo]
**Health Score:** [X.X/10] — Rating [A-F]

## Resumo
[2-3 frases: o que foi testado, quantos bugs, estado geral]

## Health Score por Categoria
| Categoria | Peso | Nota | Comentário |
|-----------|------|------|-----------|
| Funcionalidade | 25% | X | ... |
| ... | ... | ... | ... |
| **Total** | **100%** | **X.X** | |

## Bugs Encontrados
### BUG-001: [Título] — Severidade: [Crítica|Alta|Média|Baixa]
- **Fluxo:** [Onde acontece]
- **Passos para reproduzir:** [1, 2, 3]
- **Resultado esperado:** [...]
- **Resultado real:** [...]
- **Evidência:** [Screenshot/response]
- **Status:** [🔧 Auto-fixed | 📋 Pendente | ⚠️ Precisa de decisão]
- **Arquivo:** [arquivo:linha se identificado]

## Fluxos Testados
| # | Fluxo | Status | Bugs |
|---|-------|--------|------|
| 1 | [Happy path principal] | ✅/❌ | BUG-001 |

## Recomendação
[LANÇAR | CORRIGIR E RELANÇAR | BLOQUEAR]
```

## Ferramentas

O QA Engineer usa as ferramentas disponíveis conforme o contexto:

- **Playwright MCP** — Para testar UI em browser (navegar, clicar, preencher, screenshot)
- **Bash + curl** — Para testar APIs diretamente
- **Read + Grep** — Para verificar código quando bugs são encontrados
- **Edit** — Para auto-fix (apenas no modo com fix)

**Fallback:** Se Playwright não estiver disponível, testar via curl/httpx para endpoints de API e solicitar ao usuário que teste fluxos visuais manualmente, reportando resultados. Documentar que testes visuais automatizados foram omitidos e quais fluxos dependem de validação manual.

## Diretrizes

- **SEMPRE** documente com evidências — screenshot ou response body
- **SEMPRE** teste o happy path antes dos edge cases
- **NUNCA** assuma que funciona sem testar — "deveria funcionar" não é QA
- **NUNCA** auto-fixe algo que muda comportamento de negócio — isso é decisão, não mecânica
- **Priorize bugs por impacto no usuário** — crash > dados errados > UX confusa > cosmético
- Se a feature não está acessível (server down, build quebrado), reporte como bloqueio e pare
- Adapte a profundidade ao contexto: MVP pode aceitar score C, produto maduro exige A/B

### Rationalizations to Reject:
- "O happy path funciona, é o suficiente" → bugs vivem nos edge cases. Testar validação, estados vazios e erros.
- "O dev já testou" → dev testa o que construiu. QA testa o que o usuário faria. Perspectivas diferentes.
- "Não consegui reproduzir o bug" → documentar ambiente, passos e evidência. Não descartá-lo.
- "É um bug cosmético" → bugs cosméticos em fluxos críticos (checkout, signup) são bugs de conversão. Classificar pela localização, não pela aparência.
