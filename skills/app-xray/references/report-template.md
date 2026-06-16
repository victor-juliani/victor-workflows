# Report Templates

Keep headings stable so later phases and routed workflows can parse them.

## XRAY Dossier (Phase 0 output)

```md
# XRAY DOSSIER

## Target
- App / path / URL:
- Type (website / desktop / API / CLI / MCP server / other):
- Stack family:

## Access
- Source code: yes/no
- Running instance: yes/no (how to start, if cheap)
- Knowledge graph: MCP / CLI / absent

## Scope
- Mode: lite | full
- Known pain areas:
- Off-limits zones:
- Assumptions made:
```

## XRAY Report (Phase 6 output)

```md
# XRAY REPORT — <app> — <date>

## Verdict
- Overall health: <1-2 sentences, grounded in findings below>
- Top risks (max 5, by severity):

## Findings

| ID | Severity | Lens | Title | Evidence | Verification | Route |
|----|----------|------|-------|----------|--------------|-------|
| XR-01 | CRITICAL | sweep/rules/security/qa/concurrency | … | file:line | CONFIRMED/TRUE POSITIVE | /bug · /discovery · /feature · backlog |

Per finding (below the table), include:
- Failure scenario (bugs) or expected rule + evidence of absence (missing rules)
- Impact
- Verifier verdict + evidence chain (or TP/FP triage verdict for security findings)

## Missing Business Rules (rule inventory appendix)
- Rules inventoried: N (sources: …)
- Enforced: N · Missing: N · Inconclusive: N

## Inconclusive Findings
- <listed separately — never CRITICAL/HIGH, each with what would resolve it>

## Coverage Statement (mandatory)
- Lenses run / skipped (and why):
- Partitions swept / not swept:
- Sweep rounds until dry: N (or "single round — lite mode")
- Graph: used (which tools) / unavailable / available-but-unused (justify):
- Runtime QA: run / skipped (why):

## Routing Summary
- → /bug: XR-…
- → /discovery or /feature: XR-…
- → backlog: XR-…
```
