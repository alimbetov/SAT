# EDU-SAT-GAZ-EXAM-READINESS-R1A — official blueprint baseline

Status: AUTHOR_STRUCTURAL_CANDIDATE; not independent acceptance. Source commit: `dd14779ba797825818ae146d070786c09ae7652e` (existing feat/trilingual-learning-bank-r1 branch).

Machine-readable reference: [EXAM-READINESS-R1A-blueprint.json](EXAM-READINESS-R1A-blueprint.json). The official sources are linked in the JSON. No College Board question text is imported.

## Verified baseline

- All 120 RW IDs have exactly one domain-scoped proposed official skill mapping; no unmapped IDs. The 22 raw labels collapse into 11 proposed skill categories (textual and quantitative evidence separated). Raw labels and question content unchanged.
- RW difficulty: {"provisional_medium":120}. Editorial label only; independent calibration and difficulty diversity remain open.
- RW structural checks (numerators out of 120): key_consistency=120; distinct_four_options=120; explanation_en_ru_kk=120; hints_en_ru_kk=120; mnemonic_en_ru_kk=120; recall_en_ru_kk=120; transfer_complete=120; rationales_all_four_en_ru_kk=120. Structural consistency is not proof of answer correctness or instructional quality.
- 60 SAT Math items have observed domain counts; item-level skill mapping is pending. Remaining 12 canonical banks require scope classification and mapping where SAT-relevant. Foundation/CS content must not be counted automatically as SAT exam coverage.

| RW domain | Existing | Target | Additional |
|---|---:|---:|---:|
| Information and Ideas | 31 | 156 | 125 |
| Craft and Structure | 32 | 168 | 136 |
| Expression of Ideas | 27 | 120 | 93 |
| Standard English Conventions | 30 | 156 | 126 |

## Next acceptance sequence

R1B: map applicable math items and classify all 14 registered banks; distinguish SAT-aligned, prerequisite, and out-of-scope. Report uncovered skills, exact IDs and source SHA; require independently checked semantic mappings before R1 acceptance.

R2A: independent review of 120 RW items (unique defensible key, evidence, distractor quality, English authenticity, reasoning demand, translation consistency, transfer independence, editorial difficulty). Record reviewer identity/role and exact content digest; do not fabricate independent review. R2B/C: 120→300→600 original items with EN exam text, EN/RU/KK pedagogy and complete hints, rationales, recall and transfer; target domain quotas are project guidance, not an official bank requirement. Preserve original IDs/keys unless separately qualified.

R3: audit the 193 reported Hard/Challenge items and their domain distribution; verify actual difficulty. Proposed Challenge target 150–200 is not an official requirement. R4: dynamic memory coverage denominator for each published bank version.

R5/R6: implement restricted reserve per [R9 architecture](qualification/R9-CLOSED-RESERVE-ARCHITECTURE.md). 294 = three disjoint fixed 98-item forms OR two 147-item branching pools (49 common first-module items and 98 items across two second-module routes). 600 supports six fixed forms OR four 147-item pools plus 12 spare items, subject to domain/skill balancing. Existing 12-item public demo is excluded; never commit reserve prompts or keys. Separate author and independent reviewer and verify family overlap, exposure, leakage and immutable versions.

R7: adaptive exam simulator with timed 27/22 item modules, no hints/feedback during the exam, English exam UI, MCQ and math SPR, two routing paths, reproducible forms and exposure enforcement. Internal results are practice metrics; no claim of official 400–1600 equivalence without calibration. R8: use previously unseen official Bluebook forms for external benchmark; anonymized individual baseline and repeat results, no student personal data in Git.

No runtime changes, CI execution, new items, independent semantic review or learner evidence in R1A. Exact-SHA CI acceptance remains pending.
