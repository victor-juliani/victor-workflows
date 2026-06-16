# victor-workflows

Um pacote portátil para **Claude Code**: um SDLC opinativo montado a partir de *skills*,
*subagentes* especialistas e *slash commands*. Cobre o ciclo completo de engenharia assistida por
agente — **discovery → feature → bug** — mais **x-ray** de aplicação inteira, **init** de
repositório e **release** versionada, com *quality gates* que bloqueiam trabalho ruim antes do merge.

> 🤖 **Se você é um agente Claude Code** e o usuário apontou você para este repositório: vá direto
> para **[Instalação (para um agente Claude Code)](#instalação-para-um-agente-claude-code)** e execute
> os passos na ordem. Depois de instalar, leia **[`ORCHESTRATION.md`](./ORCHESTRATION.md)** para
> entender como as peças se encaixam e replicar a camada de orquestração no `CLAUDE.md`.

---

## O que está incluído

| Camada | Conteúdo |
|--------|----------|
| **Slash commands** (entrypoints) | `/discovery` · `/feature` · `/bug` · `/xray` · `/init` · `/release` |
| **Skills (21)** | os 5 workflows acima + 16 lentes auxiliares: `product-review`, `architect-review`, `plan-critic`, `local-code-review`, `whitebox-pentest`, `blackbox-pentest`, `qa-engineer`, `frontend-design`, `frontend-auditor`, `design-discovery`, `testing-strategy`, `agent-docs`, `atualizar-docs`, `padronizacao-de-codigo`, `production-readiness`, `release-workflow` |
| **Subagentes (8)** | `feature-mapper`, `integration-checker`, `concurrency-analyst`, `chaos-engineer`, `data-analyst`, `legal-compliance-checker`, `sprint-prioritizer`, `deep-researcher` |
| **Docs** | `docs/quality-gates.md` (regras de bloqueio dos gates) · [`ORCHESTRATION.md`](./ORCHESTRATION.md) (camada de orquestração para replicar no `CLAUDE.md`) |

100% Claude Code, sem camadas de paridade multi-harness. Varrido: não contém dados pessoais.

## Como funciona (visão rápida)

```
/init        prepara o repo (docs canônicos, templates, .gitignore)
   │
/discovery   ideia crua → framing → requisitos → risks → issues priorizadas
   │                                   │
   ├──────────────► /feature  entrega de UMA issue, com gates (Product → Plan → Impl → Test
   │                          → Review → Integration → Validation → Closure)
   └──────────────► /bug      defeito/regressão/incidente (Detective → Fixer → Impact → Closure)

/xray        audita o app INTEIRO (read-only) → roteia achados para /bug, /discovery ou backlog
/release     corta a versão depois do merge
```

Os gates e overrides completos estão em [`ORCHESTRATION.md`](./ORCHESTRATION.md) e
[`docs/quality-gates.md`](./docs/quality-gates.md).

## Requisitos

- **Claude Code.**
- **Plugin `superpowers` — OBRIGATÓRIO.** Os workflows chamam suas skills (`brainstorming`,
  `test-driven-development`, `using-git-worktrees`, `verification-before-completion`,
  `finishing-a-development-branch`, `systematic-debugging`, `writing-plans`,
  `dispatching-parallel-agents`). Sem ele, `/feature` e `/bug` perdem disciplina de TDD, worktree e
  verificação. É público no marketplace oficial.
- **Opcional — `agent-browser`** (npm, vercel-labs): screenshots e iteração visual de UI em
  `design-discovery` e `frontend-auditor`. **Auto-instala se não estiver na máquina.** Fallback:
  Playwright MCP; se nenhum, screenshots manuais.
- **Opcional — `code-review-graph`** (MCP + CLI): pré-scan estrutural (risk score, test gaps,
  affected flows). Fallback gracioso — tudo funciona sem ele, só perde precisão.

---

## Instalação (para um agente Claude Code)

> Você (agente) tem filesystem e shell. Execute os passos a partir da **raiz deste repositório
> clonado**. A instalação é **global** (`~/.claude/`), replicando o pacote como user-level — é o que
> os slash commands e skills esperam. **Confirme com o usuário antes de qualquer passo que
> sobrescreva arquivos existentes** (especialmente o `CLAUDE.md`).

### 0. Pré-requisito: plugin `superpowers`

Verifique se já está instalado (procure a skill `superpowers:brainstorming`). Se **não** estiver,
peça ao usuário para instalar — *plugin install é interativo, o agente não consegue fazê-lo sozinho*:

> No Claude Code, rode `/plugin`, adicione o marketplace oficial (`claude-plugins-official`) se ainda
> não estiver presente, e instale **`superpowers`**. Depois retome esta instalação.

Não prossiga para o passo 3 sem o `superpowers` — os workflows dependem dele.

### 1. Copiar skills, subagentes e comandos para `~/.claude/`

```bash
PACK="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/commands ~/.claude/docs

# Pré-checagem de conflito: skills de mesmo nome que já existam (revise antes de sobrescrever)
for d in "$PACK"/skills/*/; do
  n="$(basename "$d")"; [ -e "$HOME/.claude/skills/$n" ] && echo "JÁ EXISTE: skills/$n"
done

# Copiar (sobrescreve nomes iguais — faça backup se a pré-checagem acima listou algo)
cp -R "$PACK"/skills/*            ~/.claude/skills/
cp    "$PACK"/agents/*.md         ~/.claude/agents/
cp    "$PACK"/commands/*.md       ~/.claude/commands/
```

### 2. Instalar os docs de referência

```bash
cp "$PACK"/docs/quality-gates.md  ~/.claude/docs/quality-gates.md   # caminho esperado pelas skills
cp "$PACK"/ORCHESTRATION.md       ~/.claude/docs/orchestration.md   # referência da camada de orquestração
```

> As skills `feature-workflow` e `whitebox-pentest` referenciam `~/.claude/docs/quality-gates.md`
> diretamente — por isso este passo é necessário, não opcional.

### 3. Replicar a camada de orquestração no `CLAUDE.md`

1. Abra `~/.claude/CLAUDE.md` (crie se não existir).
2. Em `ORCHESTRATION.md`, copie o conteúdo da seção **"Bloco para o CLAUDE.md"**.
3. **Integre** esse bloco no `CLAUDE.md` como uma nova seção — **sem sobrescrever** o que já estiver
   lá. Se o usuário já tem regras de workflow, concilie em vez de duplicar.

### 4. Verificar

```bash
echo "skills:   $(ls -1 ~/.claude/skills | wc -l | tr -d ' ')"
echo "agents:   $(ls -1 ~/.claude/agents/*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "commands: $(ls -1 ~/.claude/commands/*.md 2>/dev/null | wc -l | tr -d ' ')"
test -f ~/.claude/docs/quality-gates.md && echo "quality-gates.md: OK" || echo "quality-gates.md: FALTANDO"
```

Confirme também que `superpowers` está ativo (passo 0) e anuncie ao usuário os comandos disponíveis:
`/init`, `/discovery`, `/feature`, `/bug`, `/xray`, `/release`.

---

## Notas

- **Escopo de instalação.** O padrão é global (`~/.claude/`). Para escopo de projeto, copie para o
  `.claude/` do repositório — mas então ajuste a referência a `~/.claude/docs/quality-gates.md` nas
  skills `feature-workflow` e `whitebox-pentest`, ou instale o doc em ambos os lugares.
- **Conflitos.** O `cp` sobrescreve skills de mesmo nome. A pré-checagem do passo 1 lista colisões;
  faça backup antes se precisar preservar versões locais.
- **Atualização.** Para atualizar, repita o passo 1 (sobrescreve com a versão nova do pacote).
- **Idioma.** As skills misturam português (prosa) e inglês (identificadores técnicos),
  refletindo o estilo do autor. Os agentes leem ambos sem problema.

## Licença

MIT (ver `LICENSE`).
