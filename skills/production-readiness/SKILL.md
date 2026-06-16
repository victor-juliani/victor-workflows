---
name: production-readiness
description: Orchestrated 6-phase assessment of MVP/feature robustness, scalability,
  concurrency, resilience, and security. Dispatches specialized agents sequentially
  with accumulated context. Use when evaluating if a system is ready for production
  or needs hardening before scaling.
metadata:
  model: opus
---

# Production Readiness — Avaliação de Prontidão para Produção

## Visão Geral

Avaliação orquestrada de robustez de um MVP, feature, ou sistema completo. Executa 6 fases sequenciais, onde cada fase alimenta a próxima com findings acumulados. Produz um relatório consolidado com plano de ação priorizado.

**Anunciar:** "Iniciando avaliação de prontidão para produção: [ALVO]"

## Quando Usar

- MVP pronto que precisa ser avaliado antes de escalar
- Feature crítica que vai para produção
- Avaliação periódica de robustez do sistema
- Pré-lançamento / pré-pico de tráfego
- Pós-incidente — avaliar resiliência geral

## Quando NÃO Usar

- Código ainda em desenvolvimento ativo (use brainstorming + TDD)
- Revisão de PR simples (use code-review)
- Decisão arquitetural pontual (use architect-review)

## Pré-requisitos

- Codebase funcional (não precisa estar completo, mas precisa rodar)
- Escopo definido: qual feature, módulo, ou sistema avaliar
- Acesso ao código-fonte (não é black-box — para isso use blackbox-pentest)

## Protocolo de Execução

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCTION READINESS                          │
│                                                                  │
│  Fase 1: Feature Discovery ──────→ Mapa arquitetural            │
│       │                                                          │
│       ▼                                                          │
│  Fase 2: Revisão Arquitetural ───→ Problemas de design          │
│       │                                                          │
│       ▼                                                          │
│  Fase 3: Análise de Concorrência → Race conditions, deadlocks   │
│       │                                                          │
│       ▼                                                          │
│  Fase 4: Engenharia do Caos ────→ Cenários de falha             │
│       │                                                          │
│       ▼                                                          │
│  Fase 5: Segurança (opcional) ──→ Vulnerabilidades               │
│       │                                                          │
│       ▼                                                          │
│  Fase 6: Relatório Consolidado ─→ Plano de ação executivo       │
└─────────────────────────────────────────────────────────────────┘
```

### Fase 1 — Feature Discovery

**Executor:** Agente `feature-mapper` (Agent tool)
**Objetivo:** Mapear a arquitetura da feature/sistema alvo.

**Prompt para o agente:**
```
Você é o Feature Mapper. Analise a feature/módulo "[ALVO]" no projeto atual.

Siga seu protocolo completo:
1. Descubra todos os arquivos envolvidos
2. Mapeie a stack técnica
3. Trace os fluxos de dados com diagramas Mermaid
4. Identifique pontos de integração
5. Extraia regras de negócio
6. Catalogue dívida técnica

Entregue o relatório completo no formato do seu template.
```

**Output esperado:** Mapa arquitetural completo com diagramas, pontos de integração, e dívida técnica.

**Checkpoint:** Revisar output com o usuário antes de prosseguir. Perguntar:
- "O mapa cobre toda a feature? Falta algum módulo?"
- "Os fluxos de dados estão corretos?"

### Fase 2 — Revisão Arquitetural

**Executor:** Skill `architect-review` (invocada no contexto principal)
**Objetivo:** Avaliar decisões arquiteturais com base no mapa da Fase 1.

**Instruções para a skill:**
```
Invoque `architect-review` com este input:

Contexto da Fase 1 (Feature Map):
[INSERIR RESUMO DOS COMPONENTES, FLUXOS DE DADOS E PONTOS DE INTEGRAÇÃO]

Aplique a rubrica completa CRITICAL/WARNING/NOTE focando em:
1. Padrões arquiteturais adequados ao problema
2. Acoplamento entre componentes
3. Escalabilidade horizontal/vertical
4. Separação de responsabilidades
5. Pontos de falha únicos (SPOF)
6. Adequação da stack
```

**Output esperado:** Lista de findings classificados como `CRITICAL` / `WARNING` / `NOTE`, com recomendação por finding.

**Checkpoint (regra de bloqueio):**
- 1+ CRITICAL → BLOQUEAR Fase 3 até discussão com usuário
- 1+ WARNING → REVISAR antes de prosseguir
- Apenas NOTEs → prosseguir registrando no relatório final

### Fase 3 — Análise de Concorrência

**Executor:** Agente `concurrency-analyst` (Agent tool)
**Objetivo:** Encontrar vulnerabilidades de concorrência.

**Prompt para o agente:**
```
Você é o Concurrency Analyst. Analise a concorrência da feature/módulo "[ALVO]".

Contexto da Fase 1 (Feature Map):
[INSERIR RESUMO DOS PONTOS DE INTEGRAÇÃO E FLUXOS DE DADOS DA FASE 1]

Siga seu protocolo completo:
1. Mapeie todos os pontos de escrita
2. Construa a matriz de race conditions
3. Audite transações
4. Analise cenários de deadlock
5. Verifique idempotência
6. Recomende correções

Entregue o relatório no formato do seu template.
```

**Output esperado:** Mapa de write-points, race conditions com sequência temporal, e plano de correção.

**Checkpoint:** Apresentar análise de concorrência ao usuário. Race conditions confirmadas devem ser priorizadas antes de prosseguir para Fase 4.

### Fase 4 — Engenharia do Caos

**Executor:** Agente `chaos-engineer` (Agent tool)
**Objetivo:** Simular cenários de falha e avaliar resiliência.

**Prompt para o agente:**
```
Você é o Chaos Engineer. Analise a resiliência da feature/módulo "[ALVO]".

Contexto acumulado:
- Feature Map (Fase 1): [INSERIR RESUMO DE COMPONENTES E INTEGRAÇÕES]
- Problemas de concorrência (Fase 3): [INSERIR RESUMO DE RACE CONDITIONS ENCONTRADAS]

Siga seu protocolo completo:
1. Mapeie a topologia de falhas
2. Crie o catálogo de cenários de desastre com timeline
3. Audite timeouts e retries
4. Analise processos longos
5. Modele efeitos cascata
6. Produza o roadmap de remediação

Entregue o relatório no formato do seu template.
```

**Output esperado:** Catálogo de desastres, matriz de timeouts, cadeias de cascata, roadmap priorizado.

**Checkpoint:** Apresentar catálogo de cenários de falha ao usuário. Cenários com blast radius alto devem ser mitigados antes de prosseguir para Fase 5.

### Fase 5 — Segurança (Condicional, obrigatória por padrão)

**Executor:** Skill `whitebox-pentest` (com acesso ao código) OU `blackbox-pentest` (sem acesso) OU análise estática inline no contexto
**Objetivo:** Identificar vulnerabilidades de segurança.

**Quando executar:**
- Sempre que o sistema é acessível pela internet
- Sempre que lida com dados sensíveis (PII, pagamentos, saúde)
- Se o usuário solicitar explicitamente

**Esta fase é obrigatória por padrão** para sistemas com exposição externa ou dados sensíveis. Pode ser omitida APENAS para ferramentas internas sem PII, com aprovação explícita documentada no relatório final.

**Triagem TP/FP:** findings HIGH/CRITICAL do `whitebox-pentest` já chegam com a triagem inline de falso-positivo embutida (§3.3 do whitebox-pentest: claim restatement → data-flow → prova de exploitabilidade → veredito). Este orquestrador consome apenas os TRUE POSITIVE no relatório consolidado da Fase 6. Só TRUE POSITIVEs contam como bloqueio.

**Se omitida:** Registrar no relatório final que a fase de segurança foi omitida, o motivo, e quem aprovou a omissão.

### Fase 6 — Relatório Consolidado

**Executor:** Contexto principal (você mesmo, consolidando tudo)
**Objetivo:** Unificar todos os findings em um relatório executivo acionável.

**NÃO delegar esta fase.** Consolidar pessoalmente para garantir coerência.

## Template do Relatório Final

Criar arquivo `production-readiness-report.md` no diretório do projeto:

```markdown
# Relatório de Prontidão para Produção

**Sistema/Feature:** [nome]
**Data:** [data]
**Escopo:** [arquivos/módulos avaliados]
**Fases executadas:** [1-6, indicar se alguma foi pulada]

---

## Veredito Geral

| Dimensão | Nota (1-10) | Status |
|----------|------------|--------|
| Arquitetura | X | 🔴🟡🟢 |
| Concorrência | X | 🔴🟡🟢 |
| Resiliência | X | 🔴🟡🟢 |
| Segurança | X | 🔴🟡🟢 ou N/A |
| **Prontidão Geral** | **X** | **🔴🟡🟢** |

**Recomendação:** [PRONTO | PRONTO COM RESSALVAS | NÃO PRONTO — precisa de X antes de produção]

---

## Resumo Executivo

[3-5 parágrafos em linguagem de negócio: o que foi avaliado, principais riscos,
e o que precisa ser feito antes de escalar]

---

## Findings Críticos (ação imediata)

| # | Categoria | Problema | Impacto | Correção | Esforço |
|---|----------|---------|---------|---------|---------|
| 1 | Resiliência | API sem timeout | Cascata de falhas | Adicionar timeout 5s | Baixo |
| 2 | Concorrência | Race condition em pagamento | Cobrança duplicada | Lock otimístico | Médio |

## Findings Importantes (próximo sprint)

[Mesma estrutura]

## Findings Menores (backlog)

[Mesma estrutura]

---

## Métricas por Fase

### Fase 1 — Feature Discovery
- Arquivos mapeados: N
- Fluxos de dados: N
- Pontos de integração: N
- Itens de dívida técnica: N

### Fase 2 — Arquitetura
- Problemas encontrados: N (N críticos, N importantes)
- SPOFs identificados: N
- Padrões inadequados: N

### Fase 3 — Concorrência
- Pontos de escrita: N
- Race conditions: N (N críticas)
- Operações não-idempotentes: N de M
- Transações sem proteção: N

### Fase 4 — Resiliência
- Componentes sem timeout: N de M
- Componentes sem retry: N de M
- Cenários de desastre críticos: N
- MTTR estimado: Xmin

### Fase 5 — Segurança
[Se executada: resumo de findings]
[Se não executada: "Fase omitida — motivo: X"]

---

## Plano de Ação

### Semana 1 (Quick Wins)
- [ ] [Ação 1 — arquivo:linha]
- [ ] [Ação 2 — arquivo:linha]

### Semana 2-4 (Correções Estruturais)
- [ ] [Ação 3]
- [ ] [Ação 4]

### Mês 2+ (Hardening)
- [ ] [Ação 5]
- [ ] [Ação 6]

---

## Apêndices
- [Link para relatório completo da Fase 1]
- [Link para relatório completo da Fase 3]
- [Link para relatório completo da Fase 4]
```

## Regras de Execução

1. **Sequencial obrigatório** — Cada fase depende da anterior. Não paralelizar.
2. **Checkpoint entre fases** — Após Fase 1, revisar com o usuário antes de continuar.
3. **Contexto acumulado** — Passar resumo das fases anteriores para os agentes seguintes.
4. **Evidências obrigatórias** — Todo finding precisa de `arquivo:linha`.
5. **Não inventar** — Se o agente não encontrou problemas em uma dimensão, registrar como "Nenhum problema encontrado" — não forçar findings.
6. **Relatório no projeto** — Salvar o relatório final no diretório do projeto, não apenas no chat.

## Adaptações por Contexto

| Contexto | Adaptação |
|----------|----------|
| **MVP early-stage** (< 100 usuários) | Focar em Fases 1, 3, 4. Pular segurança se interno. |
| **Pré-lançamento** | Todas as 6 fases. Exigir 0 findings críticos. |
| **Pós-incidente** | Focar em Fase 4 (caos) com cenário do incidente como ponto de partida. |
| **Feature isolada** | Delimitar escopo rigidamente. Fase 2 pode ser leve. |
| **Sistema legado** | Fase 1 é a mais valiosa. Esperar muita dívida técnica. |

## Time Budget de Execução do Agente

Tempo de execução do agente (Claude Code) por fase. **Não inclui** o wall-clock dos checkpoints humanos entre fases.

| Fase | Execução típica | Estouro indica |
|------|-----------------|----------------|
| 1 — Feature Discovery | 3-8 min | Codebase grande demais para uma única passada — dividir escopo |
| 2 — Arquitetura | 2-5 min | Findings sendo gerados em volume alto — provavelmente é refactor, não review |
| 3 — Concorrência | 3-8 min | Muitos write-points — considerar tratar como múltiplas avaliações |
| 4 — Caos | 3-8 min | Muitas integrações externas — focar em uma família por vez |
| 5 — Segurança | 10-30 min | SAST disparando muitos findings — triagem antes de continuar |
| 6 — Relatório | 3-5 min | — |

**Total típico de execução:** 25-60 min por avaliação. Acima de 90 min sem progresso → parar e perguntar ao usuário se vale dividir o escopo.

**Uso pelo agente:** ao iniciar cada fase, anotar timestamp; se estourar 3x o limite superior sem terminar, abortar a fase, reportar o estado parcial e pedir orientação ao usuário antes de continuar.

## Comando de Ativação

O usuário pode iniciar com:
- "Avaliar prontidão para produção de [feature/sistema]"
- "Production readiness de [alvo]"
- "Esse MVP está pronto para escalar?"
- Ou invocar diretamente a skill `production-readiness`

### Rationalizations to Reject:
- "É só um MVP, não precisa de tudo" → MVP ainda precisa de error handling, logging e fallback básicos. Avaliar o que é mínimo viável, não o que é mínimo possível.
- "Vai ter pouco tráfego" → problemas de concorrência aparecem com 2 usuários simultâneos, não 2 mil. Avaliar.
- "O time vai monitorar manualmente" → monitoramento manual não escala e falha em fins de semana. Alertas automáticos são mínimo.
- "Segurança é para depois" → vulnerabilidades em produção são mais caras que prevenir. Avaliar o básico agora.
