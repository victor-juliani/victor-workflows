---
name: product-review
description: Reviews features and plans from a product/founder perspective — challenges
  scope, user experience, value proposition, and strategic fit before technical
  implementation begins. Fires AFTER brainstorming, BEFORE architect-review.
metadata:
  model: opus
---

# Product Review — Revisão de Produto

## Visão Geral

Revisão de produto com visão estratégica e de experiência do usuário. Força a pergunta que ninguém faz antes de implementar: **"Isso resolve o problema certo, da forma certa, para a pessoa certa?"**

**Anunciar:** "Executando product-review: revisão de produto antes de prosseguir para arquitetura."

## Quando Executar

**Automático (workflow trigger):**
- APÓS brainstorming gerar um conceito/spec de feature
- ANTES de `architect-review` ou `writing-plans`
- Quando a feature tem impacto em experiência do usuário

**Manual:**
- Quando o usuário pedir revisão de produto
- Quando há dúvida sobre escopo ou direção

**Não executar:**
- Refactoring puramente técnico sem impacto no usuário
- Bugfix de comportamento já definido
- Mudança de infraestrutura sem impacto visível

## Protocolo de Execução

### Fase 1 — Entendimento do Contexto

Antes de opinar, entender:

1. **O que está sendo proposto?** — Ler o output do brainstorming, spec, ou descrição da feature
2. **Para quem?** — Qual o usuário-alvo? Qual o job-to-be-done?
3. **Por quê agora?** — O que motivou essa feature? Feedback de usuário? Métrica caindo? Oportunidade?
4. **O que existe hoje?** — Como o usuário resolve isso hoje (dentro ou fora do produto)?

### Fase 2 — Decisão de Escopo

Classificar a feature em um dos 4 modos:

| Modo | Quando usar | Ação |
|------|-------------|------|
| **EXPANSÃO** | A feature é claramente valiosa e o escopo proposto é insuficiente | Sugerir o que falta para entregar valor real |
| **SELETIVO** | A feature é boa mas o escopo está inflado | Cortar o que não é essencial para o primeiro release |
| **MANTER** | O escopo está adequado | Validar e prosseguir |
| **REDUZIR** | A feature não resolve o problema certo ou há formas melhores | Questionar a premissa e propor alternativa |

**Output:** Declarar explicitamente o modo escolhido e justificar.

### Fase 3 — Checklist de Produto (10 dimensões)

Avaliar cada dimensão com nota 1-5 e justificativa:

#### 1. Clareza do Problema
- O problema que essa feature resolve está claramente definido?
- Temos evidência de que os usuários realmente têm esse problema?
- Ou estamos projetando uma solução para um problema que não existe?

#### 2. Proposta de Valor
- O valor para o usuário é óbvio em menos de 5 segundos?
- O que muda na vida do usuário depois dessa feature?
- Se removêssemos essa feature amanhã, alguém reclamaria?

#### 3. Experiência do Usuário
- O fluxo é intuitivo? Quantos passos até o valor?
- O que acontece quando dá errado? O usuário entende o erro?
- Existe estado vazio? Como é a primeira experiência?
- O usuário precisa aprender algo novo?

#### 4. Escopo e Simplicidade
- Essa é a versão mais simples que entrega valor?
- O que pode ser cortado sem perder o essencial?
- Estamos resolvendo 1 problema bem ou 3 problemas mal?

#### 5. Edge Cases do Usuário
- O que acontece com 0 itens? Com 1.000 itens?
- E se o usuário fizer algo inesperado?
- E se dois usuários fizerem a mesma coisa ao mesmo tempo?
- E se o usuário quiser desfazer?

#### 6. Consistência
- A feature é consistente com o resto do produto?
- Usa os mesmos padrões de interação?
- A linguagem/nomenclatura é consistente?

#### 7. Impacto em Features Existentes
- Essa feature quebra ou confunde algo que já existe?
- Muda algum fluxo que os usuários já conhecem?
- Aumenta a complexidade cognitiva do produto?

#### 8. Métricas de Sucesso
- Como vamos saber se a feature funcionou?
- Qual a métrica primária? E a secundária?
- Temos como medir isso hoje ou precisa de instrumentação?

#### 9. Riscos de Produto
- O que pode dar errado do ponto de vista do usuário?
- Há risco reputacional? (dados errados, UX confusa, promessas não cumpridas)
- Qual o custo de reverter se não funcionar?

#### 10. Visão de Longo Prazo
- Essa feature nos leva na direção certa?
- Cria débito de produto (complexidade futura)?
- Abre ou fecha portas para evoluções futuras?

### Fase 4 — Veredito

```markdown
## Veredito de Produto

**Modo de escopo:** [EXPANSÃO | SELETIVO | MANTER | REDUZIR]

**Scorecard:**
| Dimensão | Nota (1-5) |
|----------|-----------|
| Clareza do problema | X |
| Proposta de valor | X |
| Experiência do usuário | X |
| Escopo e simplicidade | X |
| Edge cases do usuário | X |
| Consistência | X |
| Impacto em features existentes | X |
| Métricas de sucesso | X |
| Riscos de produto | X |
| Visão de longo prazo | X |
| **Média** | **X.X** |

**Recomendação:** [PROSSEGUIR | PROSSEGUIR COM AJUSTES | REPENSAR]

**Ajustes necessários (se aplicável):**
1. [Ajuste concreto + justificativa]
2. [Ajuste concreto + justificativa]

**Perguntas que precisam de resposta antes de implementar:**
1. [Pergunta que só o usuário/stakeholder pode responder]
```

## Regra de Bloqueio

- **Média ≥ 3.5 e sem dimensão ≤ 2** → PROSSEGUIR
- **Média ≥ 3.0 ou alguma dimensão ≤ 2** → PROSSEGUIR COM AJUSTES (listar ajustes obrigatórios)
- **Média < 3.0** → REPENSAR (não prosseguir para arquitetura sem resolver)

### Rationalizations to Reject:
- "O usuário já decidiu, só preciso validar" → product review existe para QUESTIONAR, não validar. Ser honesto, não diplomático.
- "É uma feature pequena, não precisa de review" → features pequenas com UX ruim acumulam atrito. Avaliar impacto no usuário.
- "O mercado vai validar" → lançar para validar é caro. A review é barata. Identificar riscos óbvios ANTES.
- "Não tenho dados suficientes para pontuar" → pontuar com a informação disponível e declarar incerteza. Não pular dimensões.

## Diretrizes

- **Seja honesto, não diplomático** — se a feature não faz sentido, diga
- **Pense como usuário, não como dev** — "é fácil de implementar" não é argumento de produto
- **Desafie premissas** — "o usuário realmente precisa disso?" é uma pergunta válida
- **Não faça scope creep** — se o escopo está bom, diga MANTER e siga em frente
- **Quantifique quando possível** — "muitos usuários" não é evidência, "47% dos churned users mencionaram X" é
- **Considere o estágio** — MVP tem tolerância diferente de produto maduro
- **Responda rápido** — essa revisão não deve levar mais que 5 minutos
- Se não tiver contexto suficiente para avaliar uma dimensão, pergunte ao usuário em vez de chutar
