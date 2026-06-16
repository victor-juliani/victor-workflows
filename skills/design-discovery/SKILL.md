---
name: design-discovery
description: Use ANTES de qualquer trabalho de UI em projeto sem docs/DESIGN.md OU quando frontend-design está gerando UIs genéricas. Entrevista o usuário sobre references visuais, extrai tokens via agent-browser (paleta, tipografia, motion, spacing), e produz docs/DESIGN.md como source-of-truth da intenção visual. Atua como soft gate antes de frontend-design. NÃO substitui brainstorming (que define O QUE construir) — define COMO deve parecer.
allowed-tools: Read Write Edit Glob Grep Bash AskUserQuestion Task
metadata:
  type: process
  model: inherit
---

# Design Discovery — Captura de Intenção Visual

## When to Use

- Iniciando trabalho de UI em projeto sem `docs/DESIGN.md`
- `frontend-design` está gerando UIs genéricas/shadcn-vanilla apesar dos prompts
- Refresh quando references visuais mudaram (rebrand, pivot de produto)
- Antes de feature substancial que toca múltiplas telas
- Usuário explicita "quero uma UI premium / profissional / com identidade"

## When NOT to Use

- Projeto já tem `docs/DESIGN.md` populado e atual → invocar `frontend-design` direto
- Hotfix de UI em componente isolado sem mudança de identidade
- Bug visual sem reframing de design system
- Trabalho não-UI (backend, infra, scripts)
- Prototipagem descartável (POC com vida útil < 1 semana)

## Rationalizations to Reject

Se você se pegar pensando isto, **PARE**:

| Pensamento | Por que está errado | Ação correta |
|---|---|---|
| "O usuário sabe o que quer, basta perguntar a cor" | Se soubesse articular, `frontend-design` já entregaria premium | Force entrevista estruturada com references concretas |
| "Vou inferir o estilo do código existente" | Código atual reflete falta de norte, não direção | Use references externas autoritativas |
| "Cor + fonte já basta, é só isso" | Identidade visual = 4 vetores (typography, color, spacing/density, motion) — falta 1, fica amador | Force sistema completo com todos os tokens |
| "Vai demorar, prototipa rápido" | Sem norte gera 3+ iterações cegas — economia falsa | Discovery curta (15-20min) supera retrabalho |
| "agent-browser falha, pula recon" | Recon ativo é o que diferencia tokens reais vs invenção do LLM | Tente; se falhar, marque "recon adiado" no DESIGN.md e siga |
| "Vou misturar 10 references, fica rico" | Mistura demais = sem identidade. 3-5 references é o sweet spot | Force escolha: máximo 5 |
| "Já tem shadcn instalado, base já existe" | shadcn vanilla é deliberadamente neutral — não é identidade | Sistema próprio sobre o shadcn, ou shadcn + registries premium |

## Workflow

### Step 0: Detect Mode

Antes de qualquer ação, classifique o modo:

```bash
# Checar existência e atualidade do DESIGN.md
test -f docs/DESIGN.md && echo "existe" || echo "ausente"
```

- **INITIAL** — `docs/DESIGN.md` não existe → workflow completo (Step 1 → 5)
- **REFRESH** — existe mas usuário pediu rebrand/refresh → workflow completo, sobrescreve
- **AUGMENT** — existe mas está incompleto (falta seção) → pula entrevista geral, foca seções faltantes
- **SKIP** — existe e está completo → reporta e encerra com "já temos design intent; invoque frontend-design direto"

Se modo for INITIAL ou REFRESH, anuncie em uma linha o que vai acontecer.

### Step 1: Interview

Conduza entrevista estruturada usando `AskUserQuestion`. Perguntas detalhadas em `references/interview-questions.md`. Núcleo obrigatório (5 perguntas):

1. **References concretas** — peça 3-5 URLs de sites/apps cuja vibe ele quer aproximar
2. **Brand voice** — técnico / playful / luxury / minimal / bold / corporate / friendly
3. **Density** — compact (Linear) / regular (Vercel) / airy (Apple, Stripe marketing)
4. **Audience principal** — quem usa? (consumidor final / dev / empresa / consultor)
5. **Anti-references** — o que NÃO quer parecer? (ex: "nada com cara de banco tradicional")

**Comportamento se usuário não tem references prontas:**

Ofereça curadoria por categoria a partir de `references/reference-libraries.md`. Ex.: "É dashboard B2B? Sugestões: linear.app, vercel.com/dashboard, height.app, attio.com — escolhe 3."

**NÃO pule esta etapa.** Sem references, recon (Step 2) não tem fonte.

### Step 2: Active Recon via agent-browser

Para cada reference, extraia tokens reais. Playbook completo em `references/recon-playbook.md`. Fluxo resumido:

```bash
# Verifica se agent-browser está disponível
command -v agent-browser >/dev/null || { npm install -g agent-browser && agent-browser install; }

# Para cada reference:
agent-browser open <url>
agent-browser screenshot --annotate /tmp/ref-<n>.png
# Extrair computed styles via `agent-browser eval` (comandos prontos em references/recon-playbook.md)
```

**Tokens a extrair por reference:**

- Palette dominante (3-5 cores) — top-level from CSS variables ou computed
- Font stack — `getComputedStyle(body).fontFamily` + headings
- Type scale — sizes em uso (h1, h2, body, small)
- Spacing rhythm — gap/padding mais comuns em containers principais
- Border radius dominante — em cards, botões, inputs
- Shadow style — tem? difusa? colorida? hard?
- Motion — observar 1-2 transições, capturar timing function se possível

**Se `agent-browser` falhar:** marque a section de Recon com `[RECON ADIADO — preencher manualmente]` e siga. NÃO inventar valores.

### Step 3: Synthesize

Combine entrevista + recon num rascunho de `docs/DESIGN.md` usando o template em `references/design-md-template.md`. Decisões durante síntese:

- **Palette** — convergir cores extraídas das references em paleta única com 9-step scale (50-950) para neutrals + 2-3 cores semantic
- **Type system** — escolher 1 display font, 1 body font, 1 mono. Scale base 16px com modular ratio 1.25 ou 1.333
- **Spacing scale** — usar 4-base: 4, 8, 12, 16, 24, 32, 48, 64
- **Motion** — easing único primário (sugestão: `cubic-bezier(0.16, 1, 0.3, 1)`) + 3 durations (150ms, 250ms, 400ms)
- **Component identity** — border-radius base + variants, shadow ramp, focus ring style

**Devil's advocate obrigatório:** antes de gravar, reler o rascunho e identificar:
- "Isto poderia ser qualquer SaaS genérico?" Se sim, força mais identidade.
- "Os anti-patterns capturam o que o usuário REJEITOU?"
- "As references aparecem refletidas em escolhas concretas, ou são citação decorativa?"

### Step 4: Validate with User

Mostre o `DESIGN.md` rascunho via Read no terminal (ou print das seções principais). Pergunte via `AskUserQuestion`:

- "Palette está alinhada?" (opções: sim / ajustar primary / ajustar accent / ajustar neutrals)
- "Type system está coerente?" (sim / trocar display / trocar body / mudar scale)
- "Motion está adequada?" (sim / mais rápido / mais lento / sem motion)
- "Density está certa?" (sim / mais compacto / mais arejado)

Itere até confirmação. Mudanças pequenas: aplique direto. Mudanças estruturais: refaça Step 3 com novo input.

### Step 5: Persist + Register

1. Gravar `docs/DESIGN.md` no projeto
2. Verificar se `docs/` está no .gitignore — se sim, alertar (DESIGN.md deve ser versionado)
3. Anunciar próximos passos:
   - "Invoque `frontend-design` agora — ele vai ler `docs/DESIGN.md` automaticamente"
   - "`frontend-auditor` vai usar este doc como spec em audits futuros"
   - "Quando references mudarem, invoque `design-discovery` novamente em modo REFRESH"

## Anti-patterns durante a skill

- **Pular entrevista** porque "o projeto é só um side project" → identidade fraca não diferencia projeto pequeno de SaaS genérico
- **Aceitar references vagas** ("algo bonito tipo Apple") → exija URL específica
- **Inventar tokens sem recon** → se agent-browser falhou, marque como adiado, não invente
- **Gravar DESIGN.md sem validação** → user precisa aprovar; mudanças depois são caras
- **Misturar identidades incompatíveis** (luxury + playful + corporate) → force escolha, não híbrido covarde

## Integração com outras skills

- **Vem ANTES de:** `frontend-design`, `frontend-auditor`
- **Vem DEPOIS de:** `superpowers:brainstorming` (O QUE construir), `product-review` (problem fit)
- **NÃO substitui:** brainstorming, product-review, architect-review
- **É lida por:** `frontend-design` (lê DESIGN.md como primeira ação), `frontend-auditor` (usa como spec), `atualizar-docs` (varre como doc canônico), `agent-docs` (lista como canonical doc)
- **Soft gate em:** `frontend-design` — avisa se DESIGN.md ausente, segue se usuário confirmar

## Reference Documents

- [interview-questions.md](references/interview-questions.md) — perguntas detalhadas com lógica condicional
- [recon-playbook.md](references/recon-playbook.md) — comandos agent-browser para extrair cada tipo de token
- [design-md-template.md](references/design-md-template.md) — template completo do docs/DESIGN.md
- [reference-libraries.md](references/reference-libraries.md) — curadoria de references por categoria (dashboard B2B, marketing site, ecommerce, etc.)
