---
name: atualizar-docs
description: Use quando o usuário pedir para auditar, atualizar, otimizar ou criar a camada de documentação e memória de um projeto. Faz varredura de arquivos markdown e do diretório de auto-memória do Claude Code (quando existir), avalia qualidade contra rubricas embutidas, detecta drift contra a realidade do código, propõe otimizações, e cria ou atualiza arquivos somente após aprovação explícita. Tem dois modos: INICIAL (primeira execução; faz inspeção pesada do código-fonte para extrair APIs públicas, rotas, schemas e gerar docs estruturais ausentes) e MANUTENÇÃO (execuções seguintes; incremental, mais leve). O modo é detectado automaticamente pelo state file `.atualizar-docs.json` na raiz do repositório.
user-invocable: true
---

# Atualizar Docs

Skill de manutenção sob demanda para a camada de documentação e memória de um projeto. Varre todos os arquivos `.md` do repositório, detecta o que existe e o que falta, audita qualidade, encontra drift contra o estado atual do código, propõe otimizações, e cria ou atualiza arquivos após aprovação explícita.

Funciona por descoberta. Não assume convenção, stack, estrutura de pastas, presença de Claude Code, nem hierarquia de docs específica. Audita o que encontra e sugere o que falta com base em sinais reais do repositório.

## Quando usar

- Usuário pede para "atualizar a documentação", "rever os .md", "fazer manutenção dos docs" ou "otimizar a memória do projeto"
- Após mudanças significativas no código que provavelmente deixaram a documentação defasada
- Antes de releases, hand-offs ou onboarding de novos integrantes
- Periodicamente, como rotina de saúde do repositório

## Quando NÃO usar

- Mudança pontual em um arquivo único e conhecido — use Edit direto
- Geração de documentação técnica de API a partir de código-fonte — fora do escopo
- Tradução de docs para outro idioma — fora do escopo

## Princípios não-negociáveis

- **Ler antes de escrever.** Toda atualização e toda criação devem ser justificadas por evidência: arquivo atual, manifesto, estrutura de pastas ou pedido explícito do usuário.
- **Aprovação humana obrigatória.** Apresentar o relatório completo e aguardar confirmação antes de qualquer Write ou Edit.
- **Atualizações cirúrgicas.** Mudar só o que está errado, defasado ou duplicado. Não reescrever conteúdo bom.
- **Criar com cautela.** Só criar arquivo novo quando há evidência clara de necessidade (ex: repositório sem README) e mesmo assim apenas após aprovação. Nunca criar sem perguntar.
- **Preservar convenções existentes.** Se o repositório já tem padrão (estrutura, headings, terminologia), seguir o padrão. Não impor estilo externo.
- **Evidência acima de opinião.** Comandos só entram se foram verificados nos manifestos. Caminhos só ficam se existirem. Comandos defasados são marcados para correção, nunca apagados em silêncio.
- **Otimização sem perda.** Reduzir verbosidade sem apagar informação acionável. Consolidar duplicação preservando o conteúdo único de cada lado.
- **Auto-memória é espaço pessoal.** O diretório de auto-memória do Claude Code é por desenvolvedor. Apenas sinalizar entradas obviamente quebradas; jamais reescrever opinião ou preferência pessoal; jamais criar entradas novas pelo skill.

## Modos de execução

A skill opera em dois modos. O modo é detectado na Fase 0 e confirmado com o usuário antes de prosseguir. O usuário pode forçar um modo passando argumento explícito (`completo` ou `manutencao`).

### Modo INICIAL — primeira execução ou refresh completo

Disparado quando:
- Não existe `.atualizar-docs.json` na raiz do repositório (a skill nunca rodou aqui)
- O usuário pediu re-execução completa explicitamente

Inclui tudo do modo MANUTENÇÃO mais a **Fase 1.7 — Inspeção pesada de código**, que lê arquivos-fonte para extrair APIs públicas, rotas HTTP, schemas de banco, comandos CLI e docstrings de módulos centrais, depois identifica lacunas de cobertura.

Pode propor a **criação de docs estruturais inteiros** (ex: `docs/api-reference.md`, `docs/architecture.md`, `docs/schema.md`) quando a categoria inteira está ausente.

Custo: alto. Pode levar minutos em repositórios grandes. Roda poucas vezes na vida de um projeto — tipicamente apenas no primeiro uso da skill.

### Modo MANUTENÇÃO — uso recorrente

Disparado quando o state file existe e o usuário não pediu execução completa.

Pula a Fase 1.7 (inspeção pesada). Mantém varredura de markdown, leitura de manifestos, detecção de drift via grep, otimização e atualização cirúrgica do que já existe.

Pode sinalizar lacunas de cobertura detectadas via manifestos ou estrutura de pastas, mas não lê arquivos-fonte em profundidade nem cria docs estruturais novos sem pedido explícito.

Custo: baixo a médio. Pode rodar semanal ou mensalmente como rotina.

### State file

O state file fica em `.atualizar-docs.json` na raiz do repositório. Formato mínimo:

```json
{
  "last_full_run": "YYYY-MM-DD",
  "last_maintenance_run": "YYYY-MM-DD",
  "version": 1
}
```

Recomenda-se commitar este arquivo para que o time veja em git log quando foi a última passada completa. Times que preferem manter como estado por desenvolvedor podem adicioná-lo ao `.gitignore` — neste caso, cada desenvolvedor tem seu próprio histórico.

A skill atualiza este arquivo no final da Fase 5, após aplicar todas as mudanças aprovadas.

## Sinergia com outros workflows e skills

Esta skill complementa, não substitui, outras skills do ambiente. Esclarecer escopos para evitar sobreposição:

### `init` — bootstrap inicial vs `atualizar-docs` — manutenção contínua

A skill `init` faz o setup pesado quando um repositório entra no ecossistema (CLAUDE.md, handbooks, gitignore, templates do GitHub, scaffolding de commit). Ao final, `init` cria um `.atualizar-docs.json` semente com `last_full_run` igual à data atual — isso permite que a primeira invocação de `atualizar-docs` rode em modo MANUTENÇÃO e não duplique trabalho.

Não invocar `init` e `atualizar-docs` em sequência. O modo INICIAL desta skill fica reservado para repositórios legados que nunca passaram pelo `init`.

### `agent-docs` — metodologia (PR-level) vs `atualizar-docs` — execução (repo-level)

`agent-docs` define **quais** docs são canônicos e **onde** moram. É invocada dentro de `feature-workflow` e `bug-workflow` (Closure Gate / Gate 4) para garantir que cada PR atualize a documentação tocada por aquela mudança.

`atualizar-docs` é o executor repo-wide. Audita todos os docs, detecta drift acumulado entre Closure Gates, otimiza, atualiza. Roda sob demanda (mensal, antes de release, após refactor grande), não a cada PR.

### Closure Gates dos workflows `/feature` e `/bug`

Esses gates já exigem que o diff final inclua test changes + doc changes via `agent-docs` e `testing-strategy`. `atualizar-docs` cobre o gap entre Closure Gates: drift que apareceu por mudanças laterais, refactor implícito, ou docs que ninguém tocou diretamente em nenhum PR.

Não duplicar a lógica do Closure Gate aqui. Quando esta skill detectar que um doc estava OK no último Closure Gate mas drifou desde então, atualizar normalmente. Quando detectar que um Closure Gate aprovou um doc com erro, reportar como blocker e pedir investigação humana.

### Skills de domínio que podem ser acionadas como follow-up

Se a skill detectar drift de tipo específico, sinalizar (não invocar diretamente) que a skill apropriada deve ser chamada na sequência:

- **Drift de convenção de código** (nomenclatura, estrutura, padrões) → recomendar `padronizacao-de-codigo`
- **Drift de suite de testes** (suites mudaram, smoke quebrou, comandos defasados) → recomendar `testing-strategy`
- **Drift de wrapper de agente** (`CLAUDE.md` gordo demais, duplicando handbook) → resolver dentro da própria `atualizar-docs`
- **Vulnerabilidade ou exposição não documentada de auth/dados/LLM** → recomendar `whitebox-pentest`

A skill em si não invoca essas outras skills automaticamente. Apenas reporta a recomendação no contrato de saída para o usuário decidir.

### Substituição do `claude-md-improver` (plugin oficial)

Onde o plugin oficial provê `claude-md-improver`, esta skill atende ao mesmo caso de uso com escopo maior (todos os `.md` do repositório, auto-memória, drift contra código). Para manutenção repo-wide, preferir `atualizar-docs`. Manter `claude-md-improver` apenas se quiser uma análise focada exclusivamente em arquivos `CLAUDE.md`.

## Workflow

### Fase 0 — Detecção de modo

Antes de qualquer varredura, detectar o modo de execução.

```bash
[ -f ".atualizar-docs.json" ] && cat .atualizar-docs.json
```

Lógica:

- **State file ausente** → propor modo INICIAL ao usuário
- **State file presente** → propor modo MANUTENÇÃO; informar a data de `last_full_run` e oferecer re-execução completa caso esteja muito antiga ou caso o usuário queira
- **Argumento explícito do usuário** (`completo` ou `manutencao`) → usar o modo solicitado, ignorando a heurística

Pergunta explícita ao usuário antes de prosseguir: "Detectei [estado do state file]. Vou rodar em modo [INICIAL/MANUTENÇÃO]. Confirma, alterna para o outro modo, ou aborta?"

Aguardar confirmação. O modo escolhido define se a Fase 1.7 será executada.

### Fase 1 — Varredura

Mapear tudo que será analisado. Salvar a lista; ela é a base das fases seguintes.

#### 1.1 Arquivos markdown do repositório

```bash
find . -type f -name "*.md" \
  -not -path "*/node_modules/*" \
  -not -path "*/.git/*" \
  -not -path "*/.worktrees/*" \
  -not -path "*/.claude/*" \
  -not -path "*/.cursor/*" \
  -not -path "*/dist/*" \
  -not -path "*/build/*" \
  -not -path "*/target/*" \
  -not -path "*/.next/*" \
  -not -path "*/.nuxt/*" \
  -not -path "*/vendor/*" \
  -not -path "*/__pycache__/*" \
  -not -path "*/.venv/*" \
  -not -path "*/venv/*" \
  -not -path "*/.terraform/*"
```

Para cada arquivo, capturar: caminho, tamanho, número de linhas, data de modificação e primeiros headings.

#### 1.2 Wrappers de agente em todos os níveis

Procurar `CLAUDE.md` na raiz, em subpastas e em packages de monorepo. Anotar onde existe.

#### 1.3 Auto-memória do Claude Code (opcional)

O Claude Code mantém memória persistente por projeto em `~/.claude/projects/<slug>/memory/`, onde `<slug>` é o caminho absoluto do projeto com `/` substituído por `-`.

```bash
SLUG=$(pwd | sed 's|/|-|g')
MEMORY_DIR="$HOME/.claude/projects/${SLUG}/memory"
[ -d "$MEMORY_DIR" ] && ls "$MEMORY_DIR"
```

Se o diretório existir, incluir `MEMORY.md` e os arquivos `*.md` apontados pelo índice. Se não existir, pular esta sub-fase em silêncio.

#### 1.4 Manifestos e fontes de verdade

Identificar arquivos que servirão como evidência para detecção de drift na Fase 3:

- **gerenciadores de pacote**: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Gemfile`, `pom.xml`, `build.gradle`, `composer.json`, `mix.exs`
- **runners e build**: `Makefile`, `Justfile`, `Taskfile.yml`, `turbo.json`, `nx.json`, `pnpm-workspace.yaml`
- **CI**: `.github/workflows/*.yml`, `.gitlab-ci.yml`, `.circleci/config.yml`, `azure-pipelines.yml`
- **containers**: `Dockerfile`, `docker-compose.yml`, `compose.yml`
- **ambiente**: `.env.example`, `.env.sample`, `.tool-versions`, `.nvmrc`, `.python-version`, `.ruby-version`

#### 1.5 Estrutura real do repositório

Listar diretórios de primeiro e segundo nível, scripts disponíveis nos manifestos e variáveis de ambiente em `.env.example`. Esta lista é o ground truth para a Fase 3.

#### 1.6 Identificar gaps

Marcar arquivos comuns que NÃO existem mas que provavelmente deveriam, segundo sinais do repositório:

| Ausente | Sinal de que deveria existir |
|---------|------------------------------|
| `README.md` | Sempre — todo repositório precisa |
| `CLAUDE.md` | Existe diretório `.claude/` ou histórico mostra uso de Claude Code |
| `CONTRIBUTING.md` | Repositório com mais de um contribuidor ativo |
| `CHANGELOG.md` | Repositório com tags de release |
| `.env.example` | `.env` está em `.gitignore` mas exemplo não existe |
| `LICENSE` | Repositório público sem licença |

Esses gaps viram propostas de criação na Fase 5 — nunca criação automática.

#### 1.6.1 Layout canônico de docs (quando o time usa o padrão `init`)

Se o repositório foi bootstrapped pela skill `init` ou segue o mesmo padrão, esperar os seguintes docs canônicos. Eles existem como source of truth do Claude Code e recebem rigor extra de drift na Fase 3:

| Doc canônico | Tema |
|--------------|------|
| `docs/agent-handbook.md` | Onboarding de agente |
| `docs/engineering-workflow.md` | Regras de workflow (PR, branch, worktree, validação) |
| `docs/testing-strategy.md` | Política de testes por stack family |
| `docs/documentation-standards.md` | Sistema de documentação canônico e gatilhos de update |

Quando esses arquivos existirem, aplicar Tipo C de avaliação com checagem reforçada: comandos batem com `package.json` / `pyproject.toml` / `Makefile`, regra de worktree aponta para `<repo>/.worktrees/`, suite de testes bate com `docs/testing-strategy.md`, e o wrapper (`CLAUDE.md`) não duplica regra que já vive aqui.

Quando ausentes mas há sinal forte de que `init` rodou (ex: `.gitmessage.txt` presente, templates em `.github/ISSUE_TEMPLATE/` no padrão), propor criação na Fase 5 e sugerir reinvocar `init` no lugar.

#### 1.7 Inspeção pesada de código (modo INICIAL apenas)

Esta sub-fase só executa em modo INICIAL. No modo MANUTENÇÃO, pular inteira.

Objetivo: extrair tudo o que está exposto pelo código que deveria ter cobertura em algum doc, e propor a criação de docs estruturais ausentes.

**Áreas a inspecionar (adaptar ao stack detectado)**

*APIs públicas exportadas*
- TypeScript / JavaScript: `export` em arquivos de `index.ts`, `index.js`, `lib/`, `src/`, `pkg/`
- Python: símbolos em `__all__` ou funções/classes sem prefixo `_` em módulos top-level
- Go: identificadores capitalizados em pacotes públicos
- Java / Kotlin: classes e métodos `public` em pacotes da API
- Rust: itens marcados `pub` em `lib.rs` e módulos exportados

*Rotas HTTP*
- Buscar handlers de rota: decoradores (`@app.get`, `@router.post`), arquivos em `routes/`, `controllers/`, `api/`, `pages/api/`, `app/api/`
- Para cada rota: método, path, handler

*Schemas de banco*
- Migrations em `migrations/`, `db/migrations/`, `prisma/`, `drizzle/`, `alembic/`
- Modelos em `models/`, `entities/`, `schema.ts`, `schema.prisma`, arquivos `*.sql`
- Para cada modelo: nome, campos principais, relações

*Comandos CLI ou scripts entry-point*
- Scripts em `bin/`, `cmd/`, `scripts/` que sejam executáveis ou registrados em manifesto
- Comandos do `setup.py` / `pyproject.toml` / `package.json` que sejam de runtime (não build)

*Docstrings e JSDoc de módulos centrais*
- Ler docstrings em arquivos de entrada e em módulos identificados como "core" pela estrutura
- Não ler arquivos de teste, fixtures, mocks, ou código gerado

**Análise de cobertura**

Para cada item extraído, conferir se aparece em algum doc varrido na Fase 1.1. Itens sem cobertura viram propostas na Fase 5:

- API pública sem doc → propor seção em `docs/api-reference.md` (ou criar o arquivo se ausente)
- Rota sem doc → propor seção em referência da API
- Schema sem doc → propor seção em `docs/schema.md` (ou criar)
- Comando CLI sem doc → propor seção em README ou `docs/cli.md`
- Módulo central sem visão de arquitetura em nenhum doc → propor `docs/architecture.md`

**Limites e custos**

- Em monorepos grandes, esta fase pode levar minutos. Permitir limitar escopo: o usuário pode pedir "rode só em `packages/api/`".
- Não ler arquivos com mais de 2000 linhas — provavelmente código gerado ou lockfile renomeado.
- Pular `node_modules`, `vendor`, `target`, `.venv`, `dist`, `build`, `__pycache__`, `.next`, `.nuxt` (já filtrados na Fase 1.1, reforçar aqui).
- Limitar leitura a até ~50 arquivos por iteração; se exceder, pedir ao usuário priorização (ex: "qual módulo é mais crítico?").

### Fase 2 — Avaliação de qualidade

Para cada arquivo encontrado na Fase 1, aplicar a rubrica que corresponde ao tipo. Pontuação 0–100, nota A–F.

#### Tipo A — Wrapper de agente (`CLAUDE.md`)

| Critério | Peso | O que checar |
|----------|------|--------------|
| Comandos acionáveis | 20 | Build, test, lint, dev presentes e copy-paste-ready |
| Arquitetura clara | 20 | Estrutura de pastas, entry points, módulos principais |
| Padrões não-óbvios | 15 | Gotchas, convenções específicas, armadilhas conhecidas |
| Concisão | 15 | Sem repetição, sem genéricos, sem explicar o óbvio |
| Atualidade | 15 | Bate com manifesto, scripts e estrutura atual |
| Wrapper fino | 15 | Não duplica conteúdo que cabe em README ou docs |

#### Tipo B — README.md

| Critério | Peso | O que checar |
|----------|------|--------------|
| Pitch claro | 20 | O que é, para quem, qual problema resolve — em até 3 linhas |
| Quickstart | 25 | Comandos mínimos do clone até rodar localmente |
| Pré-requisitos | 15 | Versões de runtime, ferramentas externas, contas necessárias |
| Estrutura | 10 | Mapa de pastas de alto nível |
| Como contribuir | 10 | Link para CONTRIBUTING ou seção própria |
| Licença e contato | 10 | Presentes quando aplicável |
| Atualidade | 10 | Comandos rodam, links funcionam |

#### Tipo C — Documentação geral em `docs/` ou pasta equivalente

| Critério | Peso | O que checar |
|----------|------|--------------|
| Propósito declarado | 15 | Primeiro parágrafo deixa claro do que trata o documento |
| Source of truth | 15 | É o lugar canônico do tema, sem competir com outro doc |
| Comandos verificados | 20 | Quando há comandos, eles batem com o repositório |
| Exemplos válidos | 15 | Trechos de código compilam contra o stack atual |
| Headings estáveis | 10 | Hierarquia clara, sem títulos vagos |
| Atualidade | 15 | Caminhos, nomes de função, env vars existem hoje |
| Sem duplicação | 10 | Não repete conteúdo de outro doc |

#### Tipo D — Arquivos de auto-memória do Claude Code

| Critério | Peso | O que checar |
|----------|------|--------------|
| Frontmatter válido | 15 | `name`, `description`, `type` presentes e coerentes |
| Tipo correto | 15 | Conteúdo bate com `user`, `feedback`, `project` ou `reference` |
| Não-óbvio | 20 | Captura conhecimento que não se infere lendo o código |
| Atualidade | 25 | Arquivos, funções, datas referenciados ainda existem |
| Concisão | 15 | Sem texto inflado, sem repetir outro registro |
| Indexado | 10 | Tem entrada em `MEMORY.md` |

#### Tipo E — Outros (`CONTRIBUTING.md`, `CHANGELOG.md`, ADRs, runbooks)

| Critério | Peso | O que checar |
|----------|------|--------------|
| Convenção do tipo | 25 | Segue formato esperado (Keep a Changelog, ADR template, etc.) |
| Atualidade | 25 | Reflete estado atual; sem itens órfãos |
| Acionabilidade | 25 | Leitor consegue executar o que o doc descreve |
| Concisão | 25 | Sem repetir outros docs |

**Faixas de nota:**

- **A (90–100)** — saudável, mudanças mínimas
- **B (70–89)** — bom, ajustes pontuais
- **C (50–69)** — cobertura básica, lacunas relevantes
- **D (30–49)** — esparso ou bem defasado
- **F (0–29)** — ausente, severamente defasado ou inválido

### Fase 3 — Detecção de drift

Comparar conteúdo de cada arquivo contra o ground truth da Fase 1. Cada item virou drift quando o documento afirma X e o repositório mostra Y.

**Checklist de drift:**

- [ ] Comando referenciado existe em `package.json`, `pyproject.toml`, `Makefile` ou equivalente?
- [ ] Caminho de arquivo ou diretório citado existe no working tree?
- [ ] Nome de função, classe ou módulo aparece em busca textual?
- [ ] Variável de ambiente listada está em `.env.example`?
- [ ] Versão de runtime declarada bate com `.nvmrc`, `.tool-versions` ou manifesto?
- [ ] Estrutura de pastas descrita bate com `find . -maxdepth 2 -type d`?
- [ ] Link interno aponta para arquivo existente?
- [ ] Entrada de auto-memória cita arquivo ou função que ainda existe?
- [ ] Workflow descrito (CI, deploy) bate com `.github/workflows/` ou equivalente?
- [ ] Dependência ou serviço externo mencionado ainda está em uso no manifesto?

Cada drift detectado vira item de correção na Fase 5.

#### 3.1 Knowledge Graph como mapa estrutural de referência (opcional)

Se o projeto tem `code-review-graph` configurado (`.code-review-graph/graph.db` E binário no `$PATH`, OU MCP server `mcp__code-review-graph__*`), use-o como fonte estrutural canônica para detectar drift entre docs e código sem ler arquivos-fonte um por um.

**Detecção:**

1. MCP? `mcp__code-review-graph__list_communities` / `mcp__code-review-graph__get_architecture_overview` / `mcp__code-review-graph__semantic_search_nodes`.
2. CLI? `code-review-graph wiki > /tmp/code-wiki.md`.
3. Nenhum: prosseguir com o checklist de drift acima (fallback gracioso).

**O que cruzar:**

- **Communities do grafo vs módulos descritos em docs** — community presente no grafo mas ausente em `docs/architecture/*` (ou equivalente) sinaliza módulo novo sem documentação. Inverso (doc cita módulo que sumiu do grafo) sinaliza doc obsoleto.
- **APIs públicas do grafo vs `docs/api-reference.md`** — funções top-level sem entrada no doc viram drift.
- **Rotas do grafo vs documentação de endpoints** — rota indexada que não aparece em nenhum `.md` vira drift.

A Fase 1.7 (modo INICIAL) já cobre extração discursiva. Em modo MANUTENÇÃO, o grafo entrega o mapa de referência em ~5s, eliminando reinvestigação repetida do código.

### Fase 4 — Otimização

Identificar oportunidades de redução sem perda de informação acionável.

**Regras de otimização:**

1. **Verbosidade** — parágrafos que explicam o óbvio, exemplos redundantes, glossário de termos do framework. Reduzir ou remover.
2. **Duplicação cross-arquivo** — regra que aparece em mais de um doc: manter no doc canônico, deixar os outros com ponteiro curto.
3. **Listas infladas** — bullets genéricos do tipo "siga boas práticas" ou "escreva código limpo". Remover.
4. **Headings vagos** — `## Notas`, `## Outros`, `## Mais informações`. Renomear ou consolidar.
5. **Comentários e TODOs antigos** — `<!-- TODO -->` sem contexto e sem responsável. Marcar para revisão.
6. **Frontmatter inconsistente** — em arquivos de memória, normalizar `name`, `description` e `type`.
7. **Wrappers grossos** — `CLAUDE.md` com mais de ~80 linhas e conteúdo que não é específico do agente. Mover para doc compartilhado.

Otimização nunca apaga conteúdo único. Em dúvida, mover para outro doc em vez de deletar.

### Fase 5 — Relatório, aprovação e aplicação

#### 5.1 Apresentar relatório consolidado

Formato fixo:

```
## Relatório de Atualização de Docs

### Resumo
- Arquivos varridos: X
- Nota média: X/100
- Arquivos a atualizar: X
- Arquivos a criar: X
- Drift items detectados: X
- Otimizações propostas: X

### Avaliação por arquivo

#### 1. ./CLAUDE.md  —  Nota: XX/100 (X)
| Critério | Pontos | Observação |
|----------|--------|------------|
| ...      | ...    | ...        |

**Drift detectado:**
- [item específico com evidência]

**Otimizações propostas:**
- [item específico]

**Mudanças sugeridas:**
- [diff resumido]

### Arquivos a criar (gaps detectados)

#### ./README.md (ausente)
**Por que criar:** repositório sem README; quickstart não existe em nenhum outro doc.
**Conteúdo proposto:** [esqueleto resumido baseado nos templates ao final do skill]

### Itens fora de escopo (apenas reportar)
- [coisas que precisam de decisão humana, sem Edit/Write automático]
```

#### 5.2 Aguardar aprovação

Pergunta explícita ao usuário: "Aprovo aplicar essas mudanças? Posso responder com `tudo`, `só os críticos`, `nenhum`, ou listar os itens específicos a aplicar."

Não aplicar nada antes da resposta.

#### 5.3 Aplicar mudanças aprovadas

Para arquivos existentes, usar `Edit` com diffs cirúrgicos. Para arquivos novos, usar `Write` com o esqueleto aprovado.

Para cada operação:
- mostrar arquivo, o que muda, motivo
- preservar indentação e formatação existentes
- manter terminologia do repositório
- em arquivo novo, partir do template no final deste skill e adaptar para o stack detectado

#### 5.4 Verificação final e atualização do state

Após aplicar tudo:

- rodar varredura rápida confirmando que comandos referenciados nos docs atualizados existem
- conferir que links internos novos não estão quebrados
- atualizar `.atualizar-docs.json` na raiz do repositório com a data atual:
  - se modo INICIAL: setar `last_full_run` e `last_maintenance_run` com a data de hoje
  - se modo MANUTENÇÃO: setar apenas `last_maintenance_run`
- se o state file não existia, criá-lo
- lembrar o usuário de commitar o state file (recomendado para coordenação do time) ou de adicioná-lo ao `.gitignore`, conforme preferência do time
- listar o que foi feito

## Templates mínimos para criação

Quando criar arquivo novo (Fase 5.3), partir destes esqueletos e adaptar para o stack e a linguagem detectados.

### README.md

````markdown
# <nome do projeto>

<uma frase: o que é, para quem, qual problema resolve>

## Pré-requisitos

- <runtime + versão>
- <ferramentas externas>

## Quickstart

```bash
<comandos do clone até rodar local>
```

## Estrutura

<mapa de pastas de alto nível>

## Como contribuir

<link para CONTRIBUTING ou seção curta>

## Licença

<licença>
````

### CLAUDE.md

````markdown
# CLAUDE.md

Wrapper fino para o Claude Code neste repositório.

## Comandos principais

```bash
<build>
<test>
<lint>
<dev>
```

## Arquitetura

<entry points, módulos principais, fluxo de alto nível>

## Convenções específicas

<padrões não-óbvios, gotchas, armadilhas>

## Documentação relacionada

<ponteiros para docs canônicos do repositório>
````

### CONTRIBUTING.md

```markdown
# Como contribuir

## Setup

<passos do clone até ambiente pronto>

## Workflow

<branch naming, PR, review, merge>

## Padrões de código

<estilo, lint, formatação>

## Testes

<como rodar, o que precisa passar antes de PR>
```

## Cuidados específicos com auto-memória

O diretório `~/.claude/projects/<slug>/memory/` é espaço pessoal do desenvolvedor. Aplicar regras extras:

- Nunca reescrever conteúdo de tipo `user` ou `feedback` — são opinião e preferência pessoal.
- Para tipo `project` ou `reference` que claramente apontam para arquivo ou função inexistente, propor remoção ou atualização — exigindo aprovação individual por entrada.
- Nunca criar entradas novas neste diretório por meio deste skill. Auto-memória se forma organicamente nas conversas.
- Atualizar `MEMORY.md` apenas para corrigir entradas órfãs (arquivo `.md` apontado não existe mais).

## Contrato de saída

Sempre devolver, ao final da execução:

1. Modo executado (INICIAL ou MANUTENÇÃO)
2. Resumo numérico (arquivos varridos, nota média, mudanças aplicadas, criações, drift resolvido; se INICIAL, também: APIs/rotas/schemas/CLI extraídos do código e itens sem cobertura)
3. Lista de arquivos modificados com caminho relativo
4. Lista de arquivos criados com caminho relativo
5. Drift items resolvidos
6. Itens deixados em aberto, com motivo (decisão humana, fora de escopo, sem evidência)
7. State file atualizado (`last_full_run` e/ou `last_maintenance_run`) e lembrete de commit/gitignore
8. Sugestão de quando rodar a próxima passada (manutenção mensal típica; nova passada INICIAL apenas em caso de refactor estrutural grande)

## Regras de segurança

- Nunca apagar arquivo `.md` sem confirmação explícita
- Nunca reescrever do zero arquivo existente — sempre Edit cirúrgico
- Nunca alterar arquivo fora do repositório atual sem aviso
- Auto-memória de outro desenvolvedor: nunca tocar
- Em monorepo com vários `CLAUDE.md`, atualizar um por vez e mostrar diff antes do próximo
- Em conflito entre dois docs, perguntar antes de escolher um lado
