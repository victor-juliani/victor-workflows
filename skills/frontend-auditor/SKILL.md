---
name: frontend-auditor
description: Use when reviewing a UI that has just been built or modified — dispara
  APÓS implementação frontend (especialmente quando frontend-design foi usada), junto
  com o QA funcional como Gate 3b do feature-workflow.
  Audita UIs existentes contra checklist visual estruturado — hierarquia, tipografia,
  espaçamento, cor, responsividade, consistência, acessibilidade, motion, formulários,
  performance e detecção de AI-slop. Complementa frontend-design (que cria) avaliando
  o que foi construído.
metadata:
  model: opus
---

# Frontend Auditor — Auditoria Visual de UI

## Visão Geral

Audita interfaces existentes contra um checklist visual estruturado. Encontra problemas de design que passam despercebidos em code review — inconsistências, hierarquia visual confusa, espaçamento irregular, problemas de responsividade, e sinais de "AI-slop" (UI genérica sem identidade).

**Anunciar:** "Executando frontend-auditor: auditoria visual de [ALVO]."

## Quando Executar

**Automático (workflow trigger):**
- APÓS implementação de frontend quando `frontend-design` foi usada na sessão
- JUNTO com `qa-engineer` (em paralelo — QA testa função, frontend-auditor testa forma)
- ANTES de `verification-before-completion`

**Manual:**
- Quando o usuário pedir revisão visual
- Quando há suspeita de que a UI "não está bonita mas não sei por quê"
- Avaliação de UI existente antes de redesign

**Não executar:**
- Backend sem interface visual
- Mudanças de lógica sem impacto visual
- Quando não há como visualizar (sem browser, sem build de frontend)

## Protocolo de Execução

### Fase 1 — Captura do Estado Atual

**Tooling:** `agent-browser` é a ferramenta primária de screenshot e interação. Se ausente, instalar sem perguntar (`npm install -g agent-browser && agent-browser install`) anunciando em 1 linha. Se `agent-browser` estiver indisponível ou falhar, usar Playwright MCP como fallback explícito.

1. **Navegar até a página/feature** via `agent-browser open <url>` (fallback: Playwright MCP)
2. **Capturar screenshots** via `agent-browser screenshot --annotate <path>.png` em 3 breakpoints (alternar com `agent-browser set device` ou viewport equivalente):
   - Mobile: 375px
   - Tablet: 768px
   - Desktop: 1440px
3. **Capturar estados relevantes:**
   - Estado vazio
   - Estado com dados
   - Estado de loading
   - Estado de erro
   - Modais/dropdowns abertos
4. **Identificar o design system** em uso (se houver DESIGN.md, Tailwind config, theme file)

### Fase 2 — Checklist Visual (12 categorias, 102 itens)

Avaliar cada categoria com nota A-F e findings específicos.

#### 1. Hierarquia Visual (8 itens)
- [ ] Há um elemento focal claro em cada tela?
- [ ] A hierarquia de informação segue a importância do conteúdo?
- [ ] CTAs primários se destacam dos secundários?
- [ ] Agrupamento visual comunica relações entre elementos?
- [ ] Whitespace é usado para criar respiração e separação?
- [ ] Há priorização clara — o mais importante é o mais visível?
- [ ] Elementos decorativos não competem com conteúdo funcional?
- [ ] A hierarquia funciona sem cor (squint test)?

#### 2. Tipografia (10 itens)
- [ ] Escala tipográfica é consistente? (h1 > h2 > h3 > body > caption)
- [ ] Máximo de 2 famílias tipográficas?
- [ ] Line-height adequado? (1.4-1.6 para body, 1.1-1.3 para headings)
- [ ] Comprimento de linha legível? (45-75 caracteres / max-width: 65ch)
- [ ] Peso tipográfico usado para hierarquia, não decoração?
- [ ] Tamanho mínimo legível? (≥ 14px body, ≥ 12px captions)
- [ ] Alinhamento consistente? (não mistura left/center sem razão)
- [ ] Texto truncado tem indicador? (ellipsis, tooltip)
- [ ] Usa `…` (ellipsis char) e não `...`? Curly quotes e não straight?
- [ ] Colunas numéricas usam `font-variant-numeric: tabular-nums`?

#### 3. Cor e Contraste (8 itens)
- [ ] Paleta de cores limitada e intencional? (não mais que 5-6 cores)
- [ ] Cores comunicam significado consistente? (vermelho = erro, verde = sucesso)
- [ ] Contraste texto/fundo ≥ 4.5:1? (WCAG AA)
- [ ] Contraste de elementos interativos ≥ 3:1?
- [ ] Não depende apenas de cor para comunicar informação? (usa ícone/texto também)
- [ ] Dark/light mode consistente? (se aplicável)
- [ ] Cores de marca aplicadas sem excesso?
- [ ] Saturação equilibrada — sem cores "gritantes" competindo?

#### 4. Espaçamento e Grid (8 itens)
- [ ] Sistema de espaçamento consistente? (múltiplos de 4px)
- [ ] Padding interno dos componentes é uniforme?
- [ ] Margins entre seções seguem ritmo vertical?
- [ ] Grid alinhado? (elementos não flutuam desalinhados)
- [ ] Espaçamento entre label e input consistente?
- [ ] Espaçamento entre itens de lista consistente?
- [ ] Gutters entre colunas uniformes?
- [ ] Não há "espaços mortos" inexplicáveis?

#### 5. Responsividade (10 itens)
- [ ] Layout adapta naturalmente entre breakpoints?
- [ ] Nenhum scroll horizontal em mobile?
- [ ] Touch targets ≥ 44x44px em mobile?
- [ ] Texto legível sem zoom em mobile?
- [ ] Imagens escalam sem distorção?
- [ ] Navegação acessível em mobile? (hamburger, bottom nav)
- [ ] Tabelas adaptam em mobile? (scroll horizontal ou stack)
- [ ] Modais/popovers funcionam em telas pequenas?
- [ ] `touch-action: manipulation` em elementos interativos?
- [ ] `overscroll-behavior: contain` em modais/drawers?

#### 6. Componentes e Consistência (8 itens)
- [ ] Botões têm estilo consistente por tipo? (primary, secondary, ghost)
- [ ] Inputs seguem o mesmo padrão visual? (border, padding, radius)
- [ ] Cards/containers têm estilo uniforme?
- [ ] Ícones são do mesmo set? (não mistura estilos)
- [ ] Estados são consistentes? (hover, active, disabled, focus)
- [ ] Feedback visual é consistente? (toasts, alerts, validação)
- [ ] Componentes reutilizados são idênticos entre páginas?
- [ ] Padrões de interação são consistentes? (delete sempre pede confirmação?)

#### 7. Iconografia e Imagens (10 itens)
- [ ] Ícones são reconhecíveis sem label? (ou têm label)
- [ ] Tamanho de ícone proporcional ao contexto?
- [ ] Imagens têm aspect ratio consistente?
- [ ] Placeholder para imagens que não carregaram?
- [ ] Avatares têm fallback? (iniciais, ícone genérico)
- [ ] Ícones decorativos não confundem com interativos?
- [ ] SVGs nítidos em todas as resoluções?
- [ ] Imagens otimizadas? (não carrega 4000px para exibir 400px)
- [ ] Imagens têm `width` e `height` explícitos? (previne CLS)
- [ ] Imagens abaixo do fold usam `loading="lazy"`?

#### 8. Motion e Transições (10 itens)
- [ ] Transições suaves entre estados? (não pisca/pula)
- [ ] Duração adequada? (100-150ms micro, 200-300ms transição, 300-500ms layout)
- [ ] Easing natural? (exponencial/quart-out para entrada, quart-in para saída)
- [ ] Loading tem indicador animado? (skeleton > spinner para conteúdo)
- [ ] Animações respeitam `prefers-reduced-motion`?
- [ ] Não há animação gratuita que distrai?
- [ ] Hover effects são sutis e informativos?
- [ ] Transições de página são suaves? (sem flash branco)
- [ ] Nunca usa `transition: all`? (propriedades listadas explicitamente)
- [ ] `will-change` removido após animação? (não permanente)

#### 9. Acessibilidade Visual (10 itens)
- [ ] Focus ring visível em todos os elementos interativos? (`:focus-visible`)
- [ ] Nunca `outline: none` sem substituto de focus visível?
- [ ] Não usa apenas cor para indicar estado (adiciona ícone/texto)?
- [ ] Texto sobre imagem tem overlay para garantir contraste?
- [ ] Labels visíveis (não apenas placeholder como label)?
- [ ] Tamanho de fonte responde a preferências do sistema?
- [ ] Links distinguíveis do texto normal? (underline ou cor + indicador)
- [ ] Formulários têm feedback visual de validação claro?
- [ ] Skip links presentes para navegação por teclado?
- [ ] Icon buttons têm `aria-label`? Async updates têm `aria-live="polite"`?

#### 10. Formulários e Interação (6 itens)
- [ ] Inputs têm `autocomplete` e `name` significativos?
- [ ] Tipos corretos de input? (`email`, `tel`, `url`, `number`, `inputmode`)
- [ ] Erros inline junto ao campo? Focus no primeiro erro ao submeter?
- [ ] Labels clicáveis? (`htmlFor` ou wrapping)
- [ ] Usa `<button>` para ações e `<a>` para navegação? (nunca `<div onClick>`)
- [ ] Confirmação em ações destrutivas? (modal ou undo window)

#### 11. Performance Visual (6 itens)
- [ ] Listas grandes (>50 itens) são virtualizadas?
- [ ] Sem layout reads no render? (`getBoundingClientRect`, `offsetHeight`)
- [ ] `<link rel="preconnect">` para domínios de CDN/assets?
- [ ] Fontes críticas com `<link rel="preload" as="font">`?
- [ ] `font-display: swap` em todas as fontes externas?
- [ ] Headings usam `text-wrap: balance` ou `text-pretty`?

#### 12. Anti-AI-Slop (8 itens)
- [ ] A UI tem identidade visual própria? (não parece template genérico)
- [ ] Ilustrações/ícones são consistentes com a marca?
- [ ] Não usa gradientes genéricos sem propósito?
- [ ] Não tem excesso de rounded corners (tudo pill-shaped)?
- [ ] Cores não são "safe defaults" sem intenção? (azul genérico por todo lado)
- [ ] Micro-interações têm personalidade?
- [ ] A tipografia tem caráter? (não é só system font sem tratamento)
- [ ] Há elementos de craft que mostram cuidado? (detalhes que humano faria)

### Fase 2.5 — Drift vs docs/DESIGN.md

Se `docs/DESIGN.md` existir (produzido por `design-discovery`), comparar a UI renderizada contra o sistema declarado:

- **Paleta:** cores em uso fora da palette declarada
- **Spacing:** paddings/margins fora do scale declarado
- **Radius:** border-radius fora dos valores declarados
- **Tipografia:** família/pesos fora do declarado
- **Motion:** durações/easings fora dos declarados

Listar cada item de drift com evidência em screenshot (anotado quando possível). Os itens de drift alimentam a nota das categorias correspondentes na Fase 3 — ex.: drift de paleta → Cor e Contraste; drift de spacing → Espaçamento e Grid; drift de tipografia → Tipografia; drift de motion → Motion e Transições.

Se `docs/DESIGN.md` não existir, registrar o skip no relatório: "sem spec declarada — auditoria contra heurísticas genéricas".

### Fase 3 — Scoring e Veredito

Nota por categoria:

| Nota | Significado | Critério |
|------|------------|---------|
| **A** | Excelente | ≥ 80% itens OK |
| **B** | Bom | 60-79% itens OK |
| **C** | Aceitável | 40-59% itens OK |
| **D** | Precisa melhorar | 20-39% itens OK |
| **F** | Reprovado | < 20% itens OK |

**Nota geral** = média ponderada (hierarquia e tipografia pesam 2x).

### Regra de Bloqueio (self-contained)

Para tornar a nota geral computável, mapear letra → número:

| Letra | Valor |
|-------|-------|
| A | 4 |
| B | 3 |
| C | 2 |
| D | 1 |
| F | 0 |

**Cálculo:** média ponderada dos valores numéricos das 12 categorias — hierarquia e tipografia pesam 2x, as demais pesam 1x. Converter o resultado de volta para letra: ≥ 3.5 → A; 2.5–3.49 → B; 1.5–2.49 → C; 0.5–1.49 → D; < 0.5 → F.

**Veredito por nota geral:**

| Nota geral | Veredito |
|------------|----------|
| **A/B** | APROVADO — prosseguir |
| **C** | AJUSTES MENORES recomendados — prosseguir se o usuário aprovar |
| **D/F** | REVISÃO NECESSÁRIA — bloquear release até corrigir e re-auditar |

Esta regra é **self-contained**: aplica-se mesmo quando a skill é invocada standalone, fora do `feature-workflow` (onde atua como Gate 3b). Não depende de nenhum gate externo para valer.

### Fase 4 — Relatório

```markdown
# Auditoria de Design: [PÁGINA/FEATURE]

**Data:** [data]
**URL:** [url testada]
**Nota Geral:** [A-F]

## Scorecard
| Categoria | Nota | Itens OK | Problemas |
|-----------|------|----------|-----------|
| Hierarquia Visual | B | 6/8 | Falta focal point na listagem |
| Tipografia | A | 8/10 | Line-height de captions |
| Cor e Contraste | C | 4/8 | Contraste insuficiente em labels |
| Espaçamento | B | 5/8 | Margins inconsistentes entre cards |
| Responsividade | C | 5/10 | Tabela quebra em mobile |
| Componentes | A | 8/8 | — |
| Iconografia | B | 7/10 | Falta fallback de avatar |
| Motion | D | 4/10 | Sem transições, flash branco |
| Acessibilidade | C | 5/10 | Focus ring invisível |
| Formulários | B | 4/6 | Falta autocomplete em inputs |
| Performance Visual | C | 3/6 | Lista sem virtualização |
| Anti-AI-Slop | B | 5/8 | Gradientes sem propósito |

## Top 5 Problemas (por impacto visual)
### 1. [Título]
- **Categoria:** [...]
- **Problema:** [Descrição específica]
- **Localização:** [arquivo:linha ou screenshot com anotação]
- **Sugestão de fix:** [CSS/HTML concreto]
- **Impacto:** [O que melhora visualmente]

## Screenshots Comparativos
### Mobile (375px)
[Screenshot + anotações]

### Desktop (1440px)
[Screenshot + anotações]

## Recomendação
[APROVADO | AJUSTES MENORES | REVISÃO NECESSÁRIA]
```

### Fase 5 — Auto-Fix (se solicitado)

Se o usuário pedir para corrigir:
1. **Priorizar CSS-first** — resolver com estilo antes de mudar estrutura
2. **Um fix por commit** — atômico, revertível
3. **Screenshot before/after** para cada fix
4. **Não mudar funcionalidade** — apenas visual
5. **Respeitar o design system existente** — não inventar novos padrões

## Diretrizes

- **SEMPRE** capture screenshots como evidência — não descreva sem mostrar
- **SEMPRE** teste em pelo menos 2 breakpoints (mobile + desktop)
- **NUNCA** reprove por gosto pessoal — use o checklist objetivamente
- **NUNCA** sugira redesign completo — sugira fixes incrementais
- **Seja específico** — "o espaçamento está errado" não ajuda; "margin-bottom do card é 12px, deveria ser 16px para seguir o sistema de 4px" ajuda
- **Fallback:** Se nem `agent-browser` nem Playwright MCP estiverem disponíveis, solicitar ao usuário screenshots manuais dos 3 breakpoints (mobile 375px, tablet 768px, desktop 1440px) antes de prosseguir com a auditoria. Se o usuário não puder fornecer screenshots, auditar pelo código CSS/HTML e documentar que screenshots não foram possíveis
- Considere o contexto: MVP pode ter nota C e estar OK; produto maduro exige A/B

### Rationalizations to Reject:
- "É um detalhe estético, não funcional" → hierarquia visual confusa é um bug de UX, não uma preferência estética.
- "Funciona no meu breakpoint" → auditar nos 3 breakpoints obrigatórios (mobile, tablet, desktop). Sempre.
- "O score está quase B" → quase B é C. Seguir a tabela, não arredondar para cima.
- "São só ajustes de CSS" → CSS mal feito causa layout shift, acessibilidade quebrada e performance degradada. Auditar.
