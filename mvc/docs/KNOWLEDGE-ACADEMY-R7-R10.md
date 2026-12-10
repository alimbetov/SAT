# Knowledge Academy R7–R10 — approved direction

Status: engineering roadmap, not evidence of completion. Work on feat/trilingual-learning-bank-r1; main unchanged. Baseline candidate 1161 questions / 989 EXTRA before R7.1A. Final learning bank target 1649; mathematics 849, English 700, computer science 100.

| Priority | Workstream | Acceptance |
|---|---|---|
| P0 | Independent Semantic Qualification | Independent teacher/reviewer solves each item before seeing the key; checks uniqueness, translations, rationale, transfer, difficulty label, H1–H3 leakage. Record question ID, content hash, reviewer, verdict, evidence; changed content invalidates acceptance. |
| P0 | Full EXTRA Coverage | 1649/1649 authored localized lessons, no fallback counted. |
| P0 | Progressive Hints | 1649/1649 individual H1–H3; H4 full solution explicitly assisted. No early answer disclosure. |
| P0 | Independent Reserve | Separate unseen original items, exposure tracking, no export to static simulator or public JSON, no overlap by semantic family, server-only keys. |
| P1 | Interactive Visual Learning | Fraction/equation, function/graph, geometry, statistics/probability, grammar labs; predict → manipulate → explain → verify → independent transfer. Keyboard and mobile accessibility, localized text, tested boundaries. Lab usage is not mastery. |
| P1 | Student Field Pilot | Consent and minimal private data; baseline → teaching → unseen assessment → delayed retest. Start with grade 6 Foundation and grade 9 SAT Bridge. No public student-level data. |
| P1 | Production Readiness | Named accounts, owner authorization, secure sessions, retention/deletion, backups/restore, privacy and security review before minors' data. |

## Execution
R7.1 English 212 → 700; proposed allocation 100 each A1/A2/B1/B2 and 300 Reading & Writing, reconcile diagnostic counts first. R7.2 mathematics EXTRA 677 → 849. R7.3 global EXTRA 989 → 1649, individual progressive hints 1649. R8 independent editorial qualification; R9 independent reserve and exam workflow; R10 field validation and release readiness. Interactive labs can develop alongside content, not replace qualification.

## Evidence rules
Separate AUTHOR_CANDIDATE, STRUCTURAL_PASS, EXACT_SHA_CI_PASS and INDEPENDENT_ACCEPTED. Never treat automated checks as independent semantic approval, or a training score as a calibrated SAT score. Append stable question IDs; protect prior history; no duplicate count for translations or drafts. Atomic updates across canonical data, registry, validators and tests. Fresh exact-SHA simulator, MVC, candidate bank qualification where applicable. Stop admission on conflicting keys, missing locales, answer leakage or new unresolved duplicate families.
