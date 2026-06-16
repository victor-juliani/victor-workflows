---
name: release-workflow
description: Orchestrate a versioned release after delivery work is merged — git/remote hygiene check, general readiness pass, semver bump, changelog, tag, publish, optional deploy, post-release verification. Tool-agnostic — detects the project's own conventions and commands instead of assuming any platform. Use when the user wants to release, publicar versão, cortar/lançar uma release, criar tag de versão, or ship what is on the default branch. Invoking release-workflow is explicit permission to dispatch subagents for these checks.
user-invocable: true
---

# Release Workflow — Cut a Versioned Release

Cobre o trecho da esteira que começa onde o `/feature` e o `/bug` terminam: o trabalho já está mergeado; falta transformá-lo em release — verificada, versionada, etiquetada, publicada e (quando aplicável) deployada.

**Princípio: agnóstico a ferramenta.** O workflow detecta as convenções do projeto (manifesto de versão, changelog, comandos de teste/build/deploy) em vez de assumir plataforma. Nunca inventar mecanismo de deploy — se o projeto não documenta um, a release termina na publicação do tag.

**Anunciar:** "Iniciando release-workflow: [PROJETO] [VERSÃO-ALVO se conhecida]"

## Quando Usar

- Cortar uma release nova (major/minor/patch) do que está na branch default
- Publicar versão com tag + changelog + (opcional) GitHub release
- Verificação pré-release: "estamos prontos para lançar?"

## Quando NÃO Usar

- Trabalho ainda não mergeado → terminar o `/feature`/`/bug` primeiro
- Deploy avulso sem versionamento → usar o comando de deploy do próprio projeto
- Hotfix de incidente ativo → `/bug` em modo incidente (a release do fix vem depois)

## Stages

### Stage 0 — Intake e Detecção de Convenções

**Executor:** contexto principal.

1. Registrar o escopo da release: versão-alvo (se o usuário deu) ou "a decidir pelo diff".
2. Detectar as convenções do projeto, nesta ordem de fonte:
   - `docs/engineering-workflow.md` e `docs/testing-strategy.md` (comandos canônicos de teste/build/smoke)
   - Manifestos de versão presentes (`package.json`, `pyproject.toml`, `Cargo.toml`, `*.gemspec`, `VERSION`, etc.) — pode haver mais de um; todos precisam ficar consistentes
   - Convenção de changelog (`CHANGELOG.md` formato Keep a Changelog, ou outro padrão já presente)
   - Mecanismo de deploy DOCUMENTADO (script, Makefile target, CI on-tag, runbook). Ausente → release termina no tag/publish.
3. Identificar o último tag de release (`git describe --tags --abbrev=0` ou `git tag --sort=-v:refname`) e enumerar os commits desde então (`git log <last-tag>..HEAD --oneline`).

**Output:** mini-dossier — convenções detectadas, último tag, commits no escopo, mecanismo de deploy (ou "nenhum").

### Stage 1 — Git & Remote Hygiene (BLOQUEANTE)

**Executor:** contexto principal (subagente `Explore` para o scan de arquivos quando o repo é grande).

Verificar, com evidência de comando:

1. **Working tree limpo** — `git status --porcelain` vazio. Sujo → BLOQUEAR (committar, stashear ou descartar com o usuário).
2. **Branch correta** — release sai da branch default (ou release branch documentada). Outra branch → confirmar intenção com o usuário.
3. **Sincronia com o remoto** — `git fetch` + ahead/behind. Behind → BLOQUEAR (pull/rebase primeiro). Ahead → os commits locais fazem parte da release? Confirmar e push antes do tag.
4. **Trabalho pendente** — PRs abertos destinados a esta release (`gh pr list` quando disponível) e branches locais não mergeadas com trabalho relevante. Pendência intencional → registrar como out-of-scope da release.
5. **CI verde no remoto** — `gh run list`/`gh pr checks` no HEAD remoto quando GitHub disponível. Vermelho → BLOQUEAR.
6. **Arquivos que não deviam estar no git** — scan de `git ls-files` procurando:
   - segredos e credenciais (`.env*` com valores, chaves, tokens, certificados) — qualquer hit é BLOQUEANTE e exige avaliação de exposição (se já foi pushed, rotacionar a credencial, não só remover o arquivo)
   - artefatos de build (`dist/`, `build/`, `__pycache__/`, `node_modules/`, binários grandes)
   - lixo de SO/editor (`.DS_Store`, `Thumbs.db`, swap files)
   - `.worktrees/` e pastas de workflow (`.claude/feature-workflow/` etc.)
   - arquivos grandes sem propósito claro (`git ls-files | xargs du -h 2>/dev/null | sort -rh | head` ou equivalente)
   Para cada achado: propor remoção do tracking + cobertura no `.gitignore`. Aplicar só com confirmação.
7. **`.gitignore` saudável** — cobre os padrões acima para evitar reincidência.

**Output:** seção `HYGIENE` do handoff — checklist com evidência por item, achados e ações tomadas.

**Regra de bloqueio:** tree sujo, behind do remoto, CI vermelho, ou segredo trackeado → corrigir antes de prosseguir. Lixo não-secreto trackeado → corrigir nesta passagem (vira parte do diff da release) ou registrar exceção justificada com aval do usuário.

### Stage 2 — Readiness Pass

**Executor:** contexto principal; subagentes para suites longas quando fizer sentido.

1. **Suite completa + lint + build** verdes, usando os comandos canônicos do Stage 0. Falha → BLOQUEAR e rotear para `/bug` (regressão) ou de volta à entrega que quebrou.
2. **Docs em dia para quem chega na versão nova:** README quickstart funciona, setup/env docs refletem a versão, breaking changes documentadas. Usar `agent-docs` para mapear superfícies canônicas quando a release muda comportamento.
3. **Consistência de versão** entre múltiplos manifestos (se houver mais de um).
4. **Primeira release ou release de marco** (1.0, mudança grande de superfície): considerar `production-readiness` como lente extra — não obrigatório para release de rotina.

**Output:** seção `READINESS` com comandos rodados e evidência.

### Stage 3 — Versão & Changelog

**Executor:** contexto principal.

1. Propor o bump semver a partir dos commits desde o último tag: breaking change → major; feature → minor; só fixes → patch. **Confirmar com o usuário** antes de aplicar.
2. Atualizar manifesto(s) de versão.
3. Atualizar changelog na convenção do projeto (criar `CHANGELOG.md` formato Keep a Changelog se não existir): seções Added/Changed/Fixed/Removed, entradas escritas para humanos (o que mudou para quem usa, não a mensagem de commit crua).
4. Rascunhar release notes (resumo curto + destaques + breaking changes + upgrade notes).

**Output:** diff de versão + changelog, release notes draft.

### Stage 4 — Tag & Publish

**Executor:** contexto principal. **Ações outward-facing — confirmar com o usuário antes do push.**

1. Commit de release (`release: vX.Y.Z` ou convenção do repo — respeitar `.gitmessage.txt` se existir).
2. Tag anotado (`git tag -a vX.Y.Z -m "..."`).
3. Push da branch + tag.
4. GitHub release com as notes (`gh release create`) quando `gh` disponível e o repo for GitHub — caso contrário, pular com nota (fallback gracioso).
5. Publicação em registry (npm, PyPI, crates) SOMENTE se o projeto documenta esse passo e o usuário confirmar.

**Output:** seção `PUBLISH` — tag, URLs, o que foi publicado onde.

### Stage 5 — Deploy (condicional)

Só quando o Stage 0 detectou mecanismo de deploy documentado.

1. Executar o comando de deploy DO PROJETO (script, Makefile, CI on-tag — não inventar). Deploy disparado por tag no CI → apenas acompanhar o pipeline.
2. Pós-deploy: rodar os smoke tests da `testing-strategy` contra o ambiente, verificar health endpoint/monitor.
3. Smoke falhou ou erro novo em produção → **rollback imediato para o tag anterior** pelo mecanismo do projeto, e rotear a investigação para `/bug` (modo incidente se houver impacto ativo).

**Output:** seção `DEPLOY` — comando, evidência de smoke, status.

### Stage 6 — Post-release & Closure

1. Verificar o estado final no remoto: tag visível, release publicada, CI do tag verde.
2. Declarar o plano de rollback em uma linha (ex.: "reverter = deploy do tag vX.Y.(Z-1)").
3. Janela curta de observação quando há telemetria (Sentry/monitor): erros novos desde o deploy?
4. Report final: versão, tag, URLs, higiene corrigida, pendências deixadas de fora da release.

## Regras de Execução

1. **Stage 1 é bloqueante** — nada de tag com tree sujo, CI vermelho ou segredo trackeado.
2. **Push, tag, release e deploy pedem confirmação** — são outward-facing e alguns são difíceis de reverter.
3. **Nunca inventar deploy** — sem mecanismo documentado, a release termina no publish.
4. **Segredo encontrado no histórico já pushed → rotacionar a credencial**, não apenas remover o arquivo.
5. **Falha em qualquer stage → parar e reportar**, nunca "seguir mesmo assim" silenciosamente.

## Stop Conditions

- Suite/CI vermelho cuja correção não é trivial → encerrar e rotear para `/bug`.
- Trabalho essencial da release ainda não mergeado → encerrar e voltar para `/feature`.
- Segredo exposto em histórico público → pausar release; tratar exposição primeiro (rotação + possível reescrita de histórico com o usuário).
- Usuário não confirma bump/push/deploy → parar no último estado seguro e reportar o que falta.

## Sinergia com Outros Workflows

| Workflow | Relação |
|----------|---------|
| `/feature`, `/bug` | Upstream — o Completion deles aponta para cá quando a entrega deve virar release |
| `/bug` (modo incidente) | Downstream do Stage 5 — smoke pós-deploy falhou com impacto ativo |
| `testing-strategy` | Fonte dos comandos de suite e smoke (Stages 2 e 5) |
| `agent-docs` | Mapeia docs canônicos que a release exige atualizar (Stage 2) |
| `production-readiness` | Lente extra opcional para primeira release ou marco |

## Output Contract

Ao finalizar, reportar: versão lançada e tag, resultado da higiene (achados + correções), evidência de readiness (comandos verdes), URLs de release/registry, status de deploy e smoke (ou "sem deploy — projeto não documenta mecanismo"), plano de rollback, e pendências explicitamente fora da release.
