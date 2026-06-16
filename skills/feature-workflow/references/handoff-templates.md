# Handoff Templates

Use these markdown structures for role handoff. Keep headings stable so later roles can parse them quickly.

## Feature Dossier

```md
# FEATURE

## Summary
- Name:
- Problem:
- Target user:
- Desired outcome:
- Source:

## Scope
- Included:
- Out of scope:

## Constraints
- Technical:
- Product:
- Operational:

## Links and Inputs
- Spec:
- GitHub issue:
- Design:
- Related code:

## Assumptions
- 
```

## Plan Handoff

```md
# PLAN

## Product Review
- Verdict:
- Scope advice:
- Success criteria:
- Mandatory adjustments:

## Solution Shape
- Architecture summary:
- Main modules:
- Key trade-offs:

## Work Split
- Backend:
- Frontend:
- DBA:
- Tests:

## Specialists and Gates
- Research required:
- Integration review required:
- Security review required:
- Design review required:
- Performance or concurrency review required:

## Test Strategy
- Unit:
- Integration:
- E2E:
- Smoke:

## Documentation Strategy
- Canonical docs to update:
- Expected doc changes:
- Wrappers impacted:
- Evidence to verify:

## Risks
- Technical:
- Product:
- Rollout:

## Rollout or Migration
- Feature flag:
- Data migration:
- Rollback plan:

## Plan Critic
- Verdict (PROCEED yes/no):
- CRITICALs (must be 0 to proceed):
- WARNINGs accepted:
- Audit rounds:

## User Approval
- Required:
- Status:
```

## Research Handoff

```md
# RESEARCH

## Questions
- 

## Options Evaluated
1. 
2.
3.

## Recommendation
- Choice:
- Why:

## Risks and Trade-offs
- 

## Sources
1.
2.
3.
```

## Implementation Handoff

```md
# IMPLEMENTATION

## Ownership
- Backend owner:
- Frontend owner:
- DBA owner:

## Backend
- Files touched:
- Tests added or updated:
- Docs added or updated:
- Validation commands:
- Open items:

## Frontend
- Files touched:
- Tests added or updated:
- Docs added or updated:
- Validation commands:
- Open items:

## DBA
- Files touched:
- Migration forward:
- Migration rollback:
- Impact summary:

## Documentation
- Canonical docs updated:
- Source of truth followed:
- Remaining doc updates:

## Integration Context
- Cross-slice dependencies:
- Open questions:
- Why scope stayed minimal:
```

## Test Handoff

```md
# TESTS

## Coverage Summary
- Unit:
- Integration:
- E2E:
- Smoke:

## Commands Run
- 

## Repository Test Updates
- Files changed:
- Strategy followed:

## Happy Path
- 

## Edge Cases
- 

## Regressions or Failures
- 

## Skipped or Missing Coverage
- 

## Functional QA (Gate 3 — when triggered, appended after the conditional lenses)
- Flows exercised:
- Health score:
- Bugs found:
- Auto-fixed:
- QA verdict:

## Verdict
- APROVAR | CORRIGIR E RETESTAR | BLOQUEAR

## Follow-up
- 
```

## Review Handoff

```md
# REVIEW

## Diff Review
- Critical findings:
- Important findings:
- Minor findings:

## Plan Alignment
- Matches approved plan:
- Deviations:

## Documentation Check
- Canonical docs updated:
- Missing doc updates:

## Integration Check
- Critical findings:
- Warning findings:
- Open items:
- Verdict:

## Security and Design Review
- Security findings:
- Design findings:

## Verdict
- APROVADO | AJUSTES OBRIGATORIOS | BLOQUEADO

## Required Follow-up
- 
```

## Gaps Handoff

```md
# GAPS

## Impact Analysis
- Non-modified files at risk:
- Adjacent features at risk:
- Hidden couplings:

## Side Effects
- 

## Graph Side Effects (optional — when the knowledge graph was used)
- Downstream consumers inspected:
- Affected flows not covered by earlier gates:
- Remaining test gaps:

## Invalidated or Weak Tests
- 

## Coverage Gaps
- 

## Documentation Gaps
- 

## Performance or Operational Gaps
- 

## Final Verdict
- APPROVE | REJECT

## Required Next Steps
- 
```

## Spike Handoff

```md
# SPIKE

## Question
- What we needed to learn:
- Decision this unblocks:
- Time-box:

## What Was Tried
- Approach:
- Worktree / throwaway code location:

## Answer
- Verdict (works / does not work / partially / inconclusive):
- Evidence:

## Remaining Unknowns
- 

## Recommendation
- Next step (feature to implement properly / different approach / drop):

## Disposal
- Spike code discarded (never merged):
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
