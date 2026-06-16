# Interview Questions — Design Discovery

Perguntas estruturadas para `AskUserQuestion`. Use as 5 obrigatórias na primeira passada e as opcionais conforme necessário.

## Obrigatórias (núcleo da entrevista)

### 1. References concretas

**Pergunta:** "Liste 3 a 5 sites ou apps cuja vibe visual você gostaria de aproximar neste projeto. Cole URLs."

**Por que importa:** sem references concretas, o recon (Step 2) não tem fonte. Force URLs específicas, não descrições vagas ("algo bonito tipo Apple" → exija a URL exata do produto/tela).

**Fallback (usuário sem refs):** ofereça curadoria via `reference-libraries.md` por categoria. Pergunte primeiro a categoria:

```
options:
  - Dashboard B2B / SaaS interno
  - Marketing site / landing
  - Ecommerce / produto físico
  - Editor / ferramenta criativa
  - Mobile app / consumer
  - Documentação / dev tools
```

### 2. Brand voice

**Pergunta:** "Escolha 3 a 5 adjetivos que descrevem a sensação que o produto deve transmitir."

**multiSelect: true** — opções (mostrar como checkbox):

- técnico (Linear, Stripe Dashboard)
- playful (Notion, Figma marketing)
- luxury (Apple, Tesla)
- minimal (Vercel, Stripe)
- bold (Substack, Framer)
- corporate (Salesforce, IBM)
- friendly (Discord, Slack)
- futurista (Arc, Raycast)
- artesanal (Things, Linear marketing)

**Validação:** se usuário escolher combinações incompatíveis (luxury + playful + corporate), avise e peça refinar — identidade híbrida sem foco é causa #1 de UI genérica.

### 3. Density

**Pergunta:** "Quanto whitespace o produto deve respirar?"

**Opções (single-select com preview):**

```
options:
  - label: Compact
    description: "Padding 12-16px, máxima informação por viewport. Ex: Linear, Height, Attio."
    preview: |
      ┌─────────────────────────────┐
      │ ▎Header                     │
      │ ▎item · item · item · item  │
      │ ▎item · item · item · item  │
      └─────────────────────────────┘
  - label: Regular
    description: "Padding 24px. Equilíbrio entre informação e respiro. Ex: Vercel, GitHub, Stripe Dashboard."
    preview: |
      ┌─────────────────────────────┐
      │                             │
      │   Header                    │
      │                             │
      │   item     item             │
      │   item     item             │
      │                             │
      └─────────────────────────────┘
  - label: Airy
    description: "Padding 32-48px. Sensação premium/marketing. Ex: Apple, Stripe homepage, Linear marketing."
    preview: |
      ┌─────────────────────────────┐
      │                             │
      │                             │
      │       Header                │
      │                             │
      │                             │
      │       item                  │
      │                             │
      │                             │
      └─────────────────────────────┘
```

### 4. Audience

**Pergunta:** "Quem é o usuário primário deste produto?"

Resposta livre via "Other". Capture:
- Cargo/persona (dev, designer, manager, consumidor, consultor SAP, etc.)
- Nível de sofisticação técnica (alta / média / baixa)
- Contexto de uso (trabalho focado / consumo casual / urgência)

### 5. Anti-references

**Pergunta:** "Que tipo de produto você NÃO quer parecer? Cite URLs ou padrões a evitar."

**Exemplos para inspirar:**
- "Nada com cara de banco tradicional"
- "Não quero a estética de SaaS dos anos 2018 (Bootstrap roxo)"
- "Sem aquele visual de plataforma de cursos online genérica"
- "Sem glassmorphism"

**Por que importa:** anti-patterns explícitos previnem 60% das decisões ruins durante geração.

---

## Opcionais (aprofundamento)

### 6. Modo de uso predominante

**Pergunta:** "O usuário vai abrir este produto por:"
- Sessões longas focadas (1h+) → otimizar para fadiga visual, low-saturation
- Visitas curtas múltiplas (5min, várias por dia) → otimizar scan rate, high-contrast em ações
- Consumo passivo (leitura) → optimizar tipografia, leading generoso

### 7. Dark mode strategy

**Pergunta:** "Dark mode é prioridade?"
- Dark-first (Linear, Arc)
- Light-first com dark suporte (Stripe, Vercel)
- Light-only (Apple marketing)

### 8. Motion comfort

**Pergunta:** "Quanta motion o produto deve ter?"
- Funcional apenas (hover, focus, accordion) — sem decoração
- Sutil (transições suaves, micro-interactions em CTAs)
- Generosa (page transitions, parallax leve, animated illustrations)
- Maximalista (Awwwards-style, scroll-driven storytelling)

### 9. Iconografia

**Pergunta:** "Estilo de ícones?"
- Lucide / Heroicons (geral, neutral)
- Tabler (técnico, denso)
- Phosphor (versátil, com weight variants)
- Radix Icons (minimal)
- Custom illustrated (SVGs próprios)

### 10. Imagery

**Pergunta:** "Imagens/ilustrações no produto?"
- Sem imagens (só UI pura)
- Fotos de produto/real (Apple style)
- Ilustrações custom (Stripe style)
- Mockups/screenshots de UI (Linear marketing style)
- Generative/AI (Midjourney, abstrato)

---

## Lógica condicional

- Se brand voice = `luxury` → forçar pergunta 7 (dark mode) e 10 (imagery)
- Se brand voice = `playful` → ampliar paleta na palette (mais cores), motion mínimo "sutil"
- Se density = `compact` → forçar pergunta 6 (sessões longas? otimizar contrast)
- Se audience = "dev" → sugerir mono font em destaque, considerar terminal aesthetics
- Se audience = "consumidor" → priorizar imagery, motion mais generosa

## Captura de respostas

Salve todas as respostas em memória temporária durante a sessão. Use no Step 3 (Synthesize) para tomar decisões concretas:

| Resposta | Decisão derivada |
|---|---|
| References extraídas | Recon ativo via agent-browser |
| Brand voice | Palette saturation, type weight, motion intensity |
| Density | Spacing scale base, component sizes |
| Audience | Type sizes, contrast ratios, density |
| Anti-refs | Anti-patterns explícitos no DESIGN.md |
| Dark mode | Definir 1 ou 2 themes na palette |
| Iconografia | Recomendação de pacote no DESIGN.md |
