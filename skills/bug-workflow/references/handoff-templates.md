# Handoff Templates

Use these markdown structures for role handoff. Keep headings stable so later roles can parse them quickly.

## Bug Dossier

```md
# BUG

## Summary
- Expected:
- Actual:
- Severity:
- Environment:
- Source:

## Reproduction
1.
2.
3.

## Evidence Provided
- Logs:
- Stack trace:
- Sentry:
- GitHub issue:
- Screenshots:

## Unverified Hypotheses
- User or issue proposed fix:
- Other hypotheses:

## Invariants to Preserve
- 

## Open Questions
- 

## Assumptions
- 
```

## Investigation Handoff

```md
# INVESTIGATION

## Reproduction Status
- Reproduced:
- Reproduction details:

## Root Cause
- Primary hypothesis:
- Why it happens:

## Evidence
- Code:
- History:
- Runtime evidence:

## Scope
- Affected files:
- Blast radius:
- Repeated pattern elsewhere:
- Documentation surfaces likely affected:

## Graph Seed (opcional — quando o knowledge graph foi usado)
- Consumers das funções suspeitas:
- Flows afetados:
- Test gaps:

## Real Impact
- User-facing impact:
- Data or financial risk:
- Operational risk:

## Alternate Hypotheses
1.
2.

## Behavior to Preserve
- 

## Recommended Minimal Fix Shape
- 
```

## Fix Handoff

```md
# FIX

## Core Classification
- Core bug:
- Why:

## Regression Test
- File:
- Before fix:
- After fix:

## Smoke Test
- Required:
- File:
- What it covers:

## Code Change
- Files touched:
- Why this is minimal:

## Repository Test Updates
- Additional test files changed:
- Why they were needed:

## Documentation Queue
- Canonical docs that still need updates before completion:

## Validation
- Regression test:
- Preserved behavior checks:
- Nearby tests:
- Lint or type checks:

## Residual Risk
- 
```

## Impact Handoff

```md
# IMPACT

## Dependency Review
- Direct code dependencies:
- Runtime or config dependencies:
- Indirect dependencies:

## Adjacent Feature Risks
- 

## Same Pattern Elsewhere
- 

## Graph Similar Functions (opcional — quando o knowledge graph foi usado)
- função | mesmo bug? (sim / não / inconclusivo)

## Test Impact
- Existing tests affected:
- Missing coverage:

## Documentation Impact
- Canonical docs affected:
- Missing doc updates:

## Verdict
- APROVADO | AJUSTES OBRIGATORIOS

## Required Follow-up
- 
```

## Postmortem Handoff

```md
# POSTMORTEM

## O Que Quebrou
- Impacto factual:
- Métricas afetadas:
- Janela de duração:

## Por Que Quebrou
- Root cause (única, confirmada):

## Detecção
- Como foi descoberto (alerta, usuário, monitor, ad-hoc):
- Tempo entre incidente e detecção:

## Mitigação
- Ação aplicada para parar o sangramento (antes do fix permanente):

## Action Items
- [ ] Ação — owner — deadline

## Persistência
- Caminho salvo (docs/postmortems/YYYY-MM-DD-<slug>.md):
```

## Communication Handoff

```md
# COMMUNICATION

## Updates Publicados
- timestamp | canal | mensagem

## Canais
- Status page:
- Slack interno:
- Email stakeholders externos:

## Próximo Update Previsto
- 
```

## Closure Handoff

```md
# CLOSURE

## Repository Test Updates
- Files changed:
- Why they were required:
- Commands rerun:

## Documentation Updates
- Files changed:
- Source of truth followed:
- Why these docs changed:

## Final Evidence
- Verified commands:
- Remaining blockers:

## Verdict
- APPROVE | REJECT
```
