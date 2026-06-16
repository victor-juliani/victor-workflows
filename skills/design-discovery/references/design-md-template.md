# DESIGN.md Template

Template completo do `docs/DESIGN.md`. Copie e preencha — TODAS as seções obrigatórias.

```markdown
# Design Intent — <Nome do Projeto>

> Documento canônico de identidade visual. Lido por `frontend-design`, `frontend-auditor`.
> Atualizar via `design-discovery` em modo REFRESH quando references mudarem.

**Última atualização:** YYYY-MM-DD
**Modo de captura:** initial | refresh | augment
**Status do recon:** completo | adiado em <seção>

---

## 1. References

3-5 produtos cuja vibe queremos aproximar. Cada um com URL + por que serve + tela específica observada.

| # | Produto | URL | Por que serve | Tela observada |
|---|---------|-----|----------------|-----------------|
| 1 | Linear  | linear.app | Density compact, navegação por teclado, foco em performance percebida | Issue tracker |
| 2 | Vercel  | vercel.com | Marketing premium, type pairing forte, motion sutil | Dashboard home |
| 3 | ...     | ...        | ...                                                                       | ...             |

**Screenshots de recon:** `<paths-locais-ou-omitir>`

## 2. Brand Voice

Adjetivos que descrevem a percepção desejada (escolher 3-5, max 5):

- [ ] técnico
- [ ] playful
- [ ] luxury
- [ ] minimal
- [ ] bold
- [ ] corporate
- [ ] friendly
- [ ] futurista
- [ ] artesanal

**Voice statement (uma frase):** "Quando alguém abre este produto, deve sentir <X> em <Y> segundos."

## 3. Audience

- **Primary:** quem usa diariamente
- **Secondary:** quem decide compra ou tem peso de aprovação
- **Anti-audience:** quem não é alvo

## 4. Palette

> Formato canônico dos tokens: **OKLCH** (`oklch(L C H)`) — é o que `frontend-design` consome. Hex apenas como referência opcional em comentário.

### Primary
- `--color-primary-500`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */ ← cor de marca dominante
- Justificativa (extraída da reference #N ou decidida)

### Accent
- `--color-accent-500`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */ ← cor de destaque (CTA, badges, foco)

### Neutrals (9-step scale)

| Token | OKLCH | Hex (ref) | Uso típico |
|-------|-------|-----------|------------|
| `--neutral-50` | `oklch(0.985 0 0)` | `#FAFAFA` | Background principal (light mode) |
| `--neutral-100` | `oklch(0.97 0 0)` | `#F5F5F5` | Background secundário, hover |
| `--neutral-200` | `oklch(0.922 0 0)` | `#E5E5E5` | Borders sutis |
| `--neutral-300` | `oklch(0.87 0 0)` | `#D4D4D4` | Borders padrão |
| `--neutral-400` | `oklch(0.708 0 0)` | `#A3A3A3` | Texto desabilitado, placeholder |
| `--neutral-500` | `oklch(0.556 0 0)` | `#737373` | Texto secundário |
| `--neutral-600` | `oklch(0.439 0 0)` | `#525252` | Texto body |
| `--neutral-700` | `oklch(0.371 0 0)` | `#404040` | Texto headings (light mode) |
| `--neutral-800` | `oklch(0.269 0 0)` | `#262626` | Background card (dark mode) |
| `--neutral-900` | `oklch(0.205 0 0)` | `#171717` | Background principal (dark mode) |
| `--neutral-950` | `oklch(0.145 0 0)` | `#0A0A0A` | Background hero (dark mode) |

### Semantic
- `--success`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */
- `--warning`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */
- `--error`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */
- `--info`: `oklch(<L> <C> <H>)` /* ref: #XXXXXX */

### Contrast notes
- Texto body sobre background: contrast ratio ≥ 4.5:1 (AA) — **requisito**; ≥ 7:1 (AAA) é aspiracional
- Acentos visuais: ≥ 4.5:1 (AA)

## 5. Typography

### Stack
- **Display** (headings grandes, marketing): `<font-family>` — peso 700/800
- **Body** (texto corrente, UI): `<font-family>` — pesos 400/500/600
- **Mono** (code, dados tabulares): `<font-family>` — peso 400

### Scale (modular ratio: 1.25)
| Token | Size | Line-height | Uso |
|-------|------|-------------|-----|
| `text-xs`   | 12px | 16px (1.33) | Caption, labels small |
| `text-sm`   | 14px | 20px (1.43) | UI text dense |
| `text-base` | 16px | 24px (1.5)  | Body padrão |
| `text-lg`   | 18px | 28px (1.56) | Body large |
| `text-xl`   | 20px | 28px (1.4)  | Subheading |
| `text-2xl`  | 24px | 32px (1.33) | H3 |
| `text-3xl`  | 30px | 36px (1.2)  | H2 |
| `text-4xl`  | 36px | 40px (1.11) | H1 |
| `text-5xl`  | 48px | 56px (1.17) | Display hero |
| `text-6xl`  | 60px | 64px (1.07) | Display marketing |

### Tracking
- Display: `-0.02em` (tighter, mais elegante)
- Body: `0`
- Caption: `0.01em` (slight loose para legibilidade)

## 6. Density

**Escolhido:** `compact` | `regular` | `airy`

| | Compact (Linear) | Regular (Vercel) | Airy (Apple) |
|---|---|---|---|
| Container padding | 12-16px | 24px | 32-48px |
| Card padding | 12px | 20px | 32px |
| Form field height | 32px | 40px | 48px |
| Gap padrão entre seções | 16px | 32px | 64px |

## 7. Spacing Scale

Base 4. Não usar valores fora do scale (sem `padding: 14px` adhoc).

```
0   →  0
1   →  4px
2   →  8px
3   →  12px
4   →  16px
5   →  20px   (raro)
6   →  24px
8   →  32px
10  →  40px
12  →  48px
16  →  64px
20  →  80px
24  →  96px
```

## 8. Component Identity

### Border radius
- Base: `8px` (cards, buttons primary)
- Small: `4px` (badges, chips)
- Large: `12px` (modais, popovers)
- Full: `9999px` (avatares, pills) — apenas em casos específicos

### Shadows (ramp completa)

```css
--shadow-sm:  0 1px 2px 0 rgba(0, 0, 0, 0.05);
--shadow-md:  0 4px 6px -1px rgba(0, 0, 0, 0.07), 0 2px 4px -2px rgba(0, 0, 0, 0.04);
--shadow-lg:  0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.04);
--shadow-xl:  0 20px 25px -5px rgba(0, 0, 0, 0.10), 0 8px 10px -6px rgba(0, 0, 0, 0.04);
--shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.15);
```

Estilo: difusa | hard | colorida (specify)

### Focus ring
```css
outline: 2px solid var(--color-accent-500);
outline-offset: 2px;
```
Nunca usar `outline: none` sem reposição visível.

### Borders
- Default border: `1px solid var(--neutral-200)`
- Strong border: `1px solid var(--neutral-300)`

## 9. Motion

### Easing curves
- **Primary** (90% dos casos): `cubic-bezier(0.16, 1, 0.3, 1)` — "out-expo", sensação premium
- **Linear** (apenas para progress bars): `linear`

> **Bounce não é opção default.** `frontend-design` trata bounce (ex: `cubic-bezier(0.34, 1.56, 0.64, 1)`) como sinal de AI-slop. Só incluir se uma reference demonstrar uso intencional de bounce — nesse caso, registrar qual reference e onde.

### Durations
- **Micro** (hover, focus): `150ms`
- **Regular** (modal open, accordion): `250ms`
- **Page** (navegação, transition principal): `400ms`

### Princípios
- Toda transição deve ter duration + easing explícitos — nunca `transition: all` sem timing
- Preferir transform/opacity sobre layout properties (top/left/width)
- `prefers-reduced-motion: reduce` deve desabilitar motion não-essencial

## 10. Anti-patterns

Padrões explicitamente **proibidos** neste projeto:

- [ ] Drop-shadow CSS default sem ramp customizada (`box-shadow: 0 1px 3px #000`) → use tokens
- [ ] `border-radius: 50%` em cards (só em avatares e pills)
- [ ] Cores fora da palette (hex literais inline)
- [ ] `padding: <valor adhoc>` fora do spacing scale
- [ ] `transition: all 0.3s ease` (genérico) — sempre especificar properties e usar easing custom
- [ ] Fontes default do sistema (`font-family: -apple-system, ...`) sem fallback explícito da brand
- [ ] Emoji como ícone de UI sério (apenas onde brand voice permite)
- [ ] Stock illustration genérica (Storyset, unDraw padrão) — substituir por ilustração custom ou ícones
- [ ] Gradient lavado low-contrast em texto
- [ ] Glassmorphism sem propósito (`backdrop-filter: blur` virou cliché)

Adicione aqui anti-patterns específicos identificados via anti-references do usuário.

## 11. Inspirations & Anti-inspirations

**Mood:** quem queremos parecer

- Reference 1, 2, 3... (do Step 1)

**Mood inverso:** quem NÃO queremos parecer

- [URL ou descrição] — por que não

## 12. Componentes premium — registries sugeridos

Quando brand voice incluir "premium" ou "luxury", considerar registries além de shadcn vanilla:

- **21st.dev** — componentes com craft alto, inspirados em Vercel/Linear
- **shadcnblocks.com** — blocos prontos (hero, pricing, dashboard)
- **ui.aceternity.com** — animated components
- **magicui.design** — motion sofisticada
- **originui.com** — variants premium

Instalar via: `npx shadcn add <url-do-registry>`

## 13. Iteration Log

Registrar mudanças significativas na identidade visual:

| Data | Mudança | Motivo |
|------|---------|--------|
| YYYY-MM-DD | Captura inicial via design-discovery | Bootstrap do projeto |
```

---

## Notas sobre o template

- **Não remover seções** ao popular — se vazia, marque `[a preencher]` em vez de deletar
- **Iteration Log** é histórico crítico — sempre adicionar entry em REFRESH
- **Anti-patterns** crescem com o uso — adicione conforme descobre o que NÃO funciona
- **Tokens em CSS variables** facilitam pickup automático por `frontend-design` e `frontend-auditor`
