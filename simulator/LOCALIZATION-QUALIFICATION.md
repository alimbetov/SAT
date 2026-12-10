# R5.6C–R7.5 localization and context qualification

Status: author-reviewed candidate, not independent linguistic/pedagogical acceptance.

## Inventory

- 14 connected banks, 1,109 unique IDs; 1,109 KK/RU/EN explanation records.
- Mixed Math 80/80 and Timed Math 44/44 localized in this increment.
- English learning stimuli remain in English by design; localized explanations do not imply translated stimuli.
- 93 structured EXTRA lessons; CS 60 items, 40 EXTRA. No CS expansion in this increment.

## Historical source context screen (R7.5A)

Screened 66 distinct Markdown source paths: 4 D1 mathematics, 4 D1 English, 2 diagnostic pilots, 10 algebra drills, 18 advanced drills, 14 data-analysis drills, 8 geometry drills, 4 mixed sets, 2 timed modules. Inspected source text for shared-context references (Use this/the/these data, for Q / for questions), table/figure references, Markdown image/HTML img markers and table rows. Also screened canonical English stems for obvious missing-context reference words.

Findings:
- Shared data for probability_conditional_probability_drill_02.md Q1–Q4 previously restored in canonical stems (40 students, Spanish 24, team 15+5). Retain that context.
- Two optional method cues in linear_equations_drill_01.md are learning hints, not missing givens.
- Diagnostic pilot answer sheet is a response form, not task data.
- Absolute-value math lines and incidental word matches are not tables or shared data.
- No further missing shared data identified by this heuristic screen. This is NOT a line-by-line import fidelity proof. Semantic review, mathematical diagrams without explicit references, and near-duplicate analysis remain open.

## Semantic clarification

PV2-MIX-PSD-10: specify median-of-halves quartile convention in EN/KK/RU; original stem preserved in source_correction. Answer remains 8 (Q1=5, Q3=13). No change to keys or question IDs.

## Mathematical evidence (R7.5B)

66 new constructed-response references: Mixed 45, Timed 21. Calculations separately evaluated in JS and checked against stored answers; Python exact Fraction references added to validate_canonical_bank.py. References bind all three stem variants and English stem. Previous 194 checks (including 40 Foundation transfer exercises) plus 66 gives 260 author-side mathematical checks. These are not independent reviews. Python and browser acceptance for successor SHA must be verified from actual CI.

## Next gates

- Complete 20 remaining legacy CS EXTRA lessons and grow CS 60 to 100; retain grade balance.
- Migrate remaining 1,016 existing non-EXTRA records; do not conflate structural completion with semantic acceptance.
- Full import fidelity and native-language review; independently validate answer/solution equivalence; near-duplicate decisions; actual exact-SHA CI acceptance.
