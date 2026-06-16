# Recon Playbook — Extração de Tokens via agent-browser

Comandos concretos para extrair tokens reais de cada reference durante Step 2.

## Pré-requisitos

```bash
command -v agent-browser >/dev/null || { npm install -g agent-browser && agent-browser install; }
```

Se falhar instalação ou execução, abortar recon ativo e seguir entrevista-only. Marcar a seção do DESIGN.md com `[RECON ADIADO]` e listar URLs pra preencher manualmente depois.

## Fluxo padrão por reference

### 1. Abrir e capturar tela principal

```bash
mkdir -p /tmp/design-discovery
agent-browser open <url-reference>
agent-browser screenshot --annotate /tmp/design-discovery/ref-<n>-home.png
```

Salve o screenshot — vai virar evidência no DESIGN.md.

### 2. Extrair palette

```bash
agent-browser eval '(() => {
  const computedColors = new Set();
  document.querySelectorAll("*").forEach(el => {
    const style = getComputedStyle(el);
    computedColors.add(style.color);
    computedColors.add(style.backgroundColor);
    computedColors.add(style.borderColor);
  });
  return [...computedColors]
    .filter(c => c && c !== "rgba(0, 0, 0, 0)" && c !== "transparent")
    .slice(0, 30);
})()'
```

Triagem manual após captura:
- Identifique 1 primary (cor de marca mais saliente, geralmente em CTA principal)
- Identifique 1 accent (cor de destaque secundário)
- Identifique a faixa de neutrals (geralmente 4-6 tons de cinza)
- Identifique semantic colors se houver (success, warning, error)

### 3. Extrair typography

```bash
agent-browser eval '(() => {
  const body = getComputedStyle(document.body);
  const h1 = document.querySelector("h1");
  const h2 = document.querySelector("h2");
  return {
    body: {
      fontFamily: body.fontFamily,
      fontSize: body.fontSize,
      lineHeight: body.lineHeight,
      fontWeight: body.fontWeight,
    },
    h1: h1 ? {
      fontFamily: getComputedStyle(h1).fontFamily,
      fontSize: getComputedStyle(h1).fontSize,
      fontWeight: getComputedStyle(h1).fontWeight,
      letterSpacing: getComputedStyle(h1).letterSpacing,
    } : null,
    h2: h2 ? {
      fontSize: getComputedStyle(h2).fontSize,
      fontWeight: getComputedStyle(h2).fontWeight,
    } : null,
  };
})()'
```

Capturar:
- Font-family principal (geralmente igual em body e headings, mas pode diferir)
- Font-family display (se diferente)
- Sizes em uso — anotar para inferir a scale (provavelmente modular: 1.25 ou 1.333)
- Letter-spacing em display (tracking negativo é sinal de identidade premium)

### 4. Extrair spacing rhythm

```bash
agent-browser eval '(() => {
  const containers = document.querySelectorAll("main, section, article, .container, [class*=card]");
  const paddings = [];
  containers.forEach(el => {
    const s = getComputedStyle(el);
    paddings.push({
      tag: el.tagName,
      p: s.padding,
      px: s.paddingLeft,
      py: s.paddingTop,
      gap: s.gap,
    });
  });
  return paddings.slice(0, 20);
})()'
```

Identifique:
- Padding mais comum em containers principais → confirma density (compact 12-16, regular 24, airy 32-48)
- Gap dominante entre seções → vira spacing-section padrão

### 5. Extrair border-radius e shadows

```bash
agent-browser eval '(() => {
  const elements = document.querySelectorAll("button, [class*=card], [class*=button], input");
  const radii = new Map();
  const shadows = new Map();
  elements.forEach(el => {
    const s = getComputedStyle(el);
    const r = s.borderRadius;
    const sh = s.boxShadow;
    radii.set(r, (radii.get(r) || 0) + 1);
    if (sh !== "none") shadows.set(sh, (shadows.get(sh) || 0) + 1);
  });
  return {
    radii: [...radii.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5),
    shadows: [...shadows.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5),
  };
})()'
```

### 6. Capturar motion (manual)

Motion é mais difícil de extrair via DOM — observe visualmente:

```bash
# Hover num botão CTA principal
agent-browser hover <ref-do-botão>
# Tirar screenshot antes/depois e ver duração estimada
```

Se possível:

```bash
agent-browser eval '(() => {
  const btn = document.querySelector("button, [role=button]");
  return btn ? {
    transition: getComputedStyle(btn).transition,
    transitionDuration: getComputedStyle(btn).transitionDuration,
    transitionTimingFunction: getComputedStyle(btn).transitionTimingFunction,
  } : null;
})()'
```

Capturar:
- Timing function (linear, ease, cubic-bezier custom)
- Duration típica (150ms, 200ms, 300ms)

### 7. Capturar focus state

```bash
agent-browser click <ref-input>
agent-browser screenshot /tmp/design-discovery/ref-<n>-focus.png
```

Observe:
- Outline visível? Cor? Width? Offset?
- Box-shadow no focus?
- Border color muda?

Esta é a "pegada" de craft mais subestimada — sites premium quase sempre têm focus state customizado.

## Consolidação cross-references

Após coletar de 3-5 references, **convergir**:

| Token | Estratégia |
|---|---|
| Primary | Escolher a cor da reference mais alinhada à brand voice — não misturar |
| Accent | Pode ser diferente do primary das refs — pode ser cor única ao projeto |
| Neutrals | Adotar a scale mais bem definida (Linear e Vercel têm boas scales) |
| Typography | Pode ser combinação: display de uma ref, body de outra |
| Spacing | Calcular médio ou escolher o que match density escolhida |
| Motion | Adotar easing+duration mais consistentes entre refs |
| Anti-patterns | Listar o que NÃO apareceu nas refs como guideline negativo |

## Quando recon falha total

Se nenhuma das 5 references for raspável (CORS, paywall, SPA pesada que não responde):

1. Marque `Status do recon: adiado` no DESIGN.md
2. Liste URLs na seção References mesmo assim
3. Use entrevista + julgamento para popular tokens com valores best-practice padrão
4. Marque cada seção com `[a refinar — recon adiado]`
5. Comunique ao usuário: "Recon ativo falhou em N references. Tokens iniciais baseados em best-practice. Refine após primeiras telas implementadas via iteração com frontend-auditor."

## Limites de tempo

Recon deve consumir no máximo **5-7 minutos**. Se estiver demorando mais:
- Pare na reference atual
- Use o que tem
- Marque o resto como adiado
- Siga para Step 3

Tempo é gate de qualidade — recon perfeito que demora 30min mata a skill na prática.
