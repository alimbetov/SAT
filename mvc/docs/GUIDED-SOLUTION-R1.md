# Guided solution R1–R3 candidate
Pre-answer explicit H4 disclosure for authored EXTRA in Simulator and MVC. MVC uses CSRF, owner profile lock, no-store and persisted pending assistance before responding; V6 expands assistance range. No attempt created by viewing. H4 counts as assisted, not independent mastery; review resets as for other assistance. Existing XP/first-score semantics unchanged (not independent mastery). No transfer answer in guided projection. Missing EXTRA explicitly indicated. H1–H3 individual authoring, actual alternate-method quality, graphical pre-answer parity and independent learner testing remain open. Exact SHA CI pending.

## R4–R6 pilot
R1–R3 exact SHA c87f89b passed Simulator 48501667763 and MVC 48501667764. Authored optional progressive_hints array of 3 localized stages for 5 foundation math and 3 English items. Fallback remains for other items. Added 2 English EXTRA lessons, global 673/1149. No new question IDs, no new visual models. Pilot only; independent review and exact successor CI pending.

## R4.1 Mathematics Foundation
35 additional individual three-stage hints, 40/40 math foundation. H2 reuses existing author hint, H1/H3 task-specific. No key changes. Independent leakage/editorial review and successor CI pending.

## R6.1A–D English Foundation closure
40/40 EXTRA and progressive hints; 40/40 math foundation progressive hints. Existing question IDs and main answer keys unchanged. English A2/B1/B2 adds 29 lessons, 30 hint sequences; R6.1A adds 7 lessons. Global 709/1149. Transfer keys checked by author reference assertions; no independent language review yet. CI successor pending. Some hints state the target rule explicitly; independent leakage review required.

## R6.2A and math pilot
Added ten diagnostic A1 EXTRA lessons (Present Simple, articles/plurals/demonstratives), ten hint sequences and five pilot linear-equation hint sequences. Global 719/1149; English 52/200, diagnostic 10/100, authored progressive hints 95. Main IDs and keys unchanged. Foundation predecessor CI not yet accepted at creation; successor CI and independent editorial review pending.

## R6.1E recovery
MVC predecessor e5f8956 failed only ExtraLessonTest EF-033: test mistakenly used legacy transfer key Although for an EXTRA transfer whose distinct stem is a noun phrase ('the heavy rain') and whose correct key is Despite. Fixed test reference and added negative Although assertion. Neither main question nor either transfer content was changed. Successor exact-SHA CI pending.

## R6.2C / R5.2
15 additional A2 diagnostic lessons (30/80 legacy diagnostic and 10/20 English pilot = 40/100 English diagnostic), global EXTRA 749; individual progressive hints 125. Added standalone guided equation lab in MVC and static simulator with integer coefficients in [-24,24], exact rational solutions, degenerate cases, and substitution verification. Existing immediate-result algebra lab retained. New model and browser tests added; predecessor fraction lab CI and successor CI pending. Standalone labs do not write question assistance or mastery events. Independent editorial qualification pending.

## R6.2F B2 diagnostic closure
25 author candidate EXTRA lessons in B2, 100/100 English diagnostic with H1–H3. Global EXTRA 840/1149 after parallel Quality Engineering additions (baseline 815, not 784). Exact CI and independent review pending. Fraction and equation original commits both passed their two qualification workflows.

## R4.2A Linear equations
20/100 algebra drills now have individual H1–H3 (H2 retains prior authored hint). Main question data and transfer keys unchanged. Independent hint leakage review remains pending.

## R6.3A Information and Ideas
16/16 EXTRA and H1–H3 (14 new lessons). Reapplied on concurrent quality HEAD 3905760 without overwriting its changes. Global EXTRA 883. New transfer prompts use A/B choices. Exact CI and independent editorial review pending.

## R4.2B Two-variable linear equations
20 additional individual hint sequences; algebra 40/100. Task-specific H1/H3, previous author hint H2. No change to keys or transfers. Editorial review pending.

## R6.3B Craft and Structure
17 additional authored EXTRA and hint sequences, Reading & Writing 33/60. Reconciled concurrent HEAD; global EXTRA 940. Exact CI and independent editorial review pending.

## R6.3C Expression of Ideas
12 additional authored EXTRA and H1–H3; Reading & Writing 45/60. Global EXTRA 962. Original question data preserved. Independent review and exact CI pending.

## R6.3D Standard English Conventions
15 additional authored EXTRA and H1–H3; Reading & Writing 60/60, English 200/200. Global EXTRA 977. Original question data preserved. Independent review and exact CI pending.

## R4.2C Linear functions
20 further hint sequences (algebra 60/100), H2 retains previous author hint. No changes to main questions or transfer keys. Independent editorial review pending.

## R4.2D–E inequalities and systems
40 additional task-specific H1/H3 sequences; retained earlier H2 author hint. Algebra 100/100 structural coverage. Existing question and transfer keys unchanged. Independent leakage and editorial qualification pending.

## R6.4A.1 English Foundation expansion
12 original questions appended to EF, preserving the first 40 IDs/positions. Three per provisional CEFR level. All have EXTRA, H1–H3, four option rationales and transfer. Registry counts and validation/tests updated: 52 EF, 212 English, 1161 total, 989 EXTRA. Independent language review, cross-bank semantic deduplication and exact-SHA CI pending. Future expansion must preserve question positions and explicit inventory gates.

## R4.3A Absolute value
20 individual H1–H3 sequences. H2 retains existing author hint. Existing IDs and keys retained, including known duplicate stems. Independent editorial and leakage review pending.

## Knowledge Academy R7.1A — English Foundation candidate integration
Eight staged items mapped to EF-053–060 (2 per provisional A1/A2/B1/B2). Existing positions and main keys preserved. EF-052 H2 rewritten to avoid explicit key disclosure. Reviewed new distractors and transfer wording; exact normalized stem comparison against existing English banks passed (not semantic deduplication). EF 60; English 220; global 1169; EXTRA 997; registry and inventory tests updated. Staged draft retained as provenance, not counted twice. Author checks only; independent language review and actual successor CI pending. Existing near-duplicate EF-017/045 remains recorded for review rather than silently altering historical questions.

## Knowledge Academy R7.2A.1 — Mixed Algebra pilot
Six existing items PV2-MIX-ALG-01–06 receive original task-specific EXTRA, H1–H3, verification, transfer and option rationales where applicable. No original question/key changes. Mixed 6/80; mathematics EXTRA 683/849; global EXTRA 1003/1169; individual hints 501/1169 (baseline 495). Updated JVM assertions and simulator fallback fixture to still-uncovered item 07. Author reference checks only; exact SHA CI and independent editorial/leakage review pending.

## Knowledge Academy R7.2A.2 — Mixed Algebra closure
14 task-specific EXTRA and H1–H3 for PV2-MIX-ALG-07–20. All original fields and keys retained; 20/20 Mixed Algebra, 20/80 Mixed Math, Mathematics EXTRA 697/849, Global EXTRA 1017/1169, hints 515/1169 based on previous inventory. New author-reference transfer checks; fallback fixture moved to uncovered Mixed Advanced item 21. Exact-SHA CI and independent review pending. Structural coverage does not imply mastery or independent correctness.

## Knowledge Academy R7.2A.3 — Mixed Advanced Mathematics pilot
Three existing items PV2-MIX-ADV-01–03 receive task-specific trilingual EXTRA, H1–H3, worked steps, verification, trap, alternative and transfer; ADV-02 has four option rationales. All source fields and keys unchanged. Mixed Math 23/80; Mathematics EXTRA 700/849; Global EXTRA 1020/1169; individual hints 518/1169 based on previous inventory. Added JVM transfer assertions and moved fallback fixtures to ADV-04 (position 24). Author reference checks only; independent editorial/leakage review and exact-SHA CI pending.

## Knowledge Academy R7.2A.3 — Mixed Advanced Mathematics closure
17 additional task-specific trilingual EXTRA and H1–H3 for PV2-MIX-ADV-04–20, including verification, alternative methods, error clinics, transfer and all MCQ rationales. Mixed Advanced 20/20, Mixed Math 40/80, Mathematics EXTRA 717/849, Global EXTRA 1037/1169, individual hints 535/1169 based on previous inventory. Original questions, IDs, options and answer keys unchanged; updated JVM count and transfer assertions and browser fallback to uncovered PSD-01 (position 41). Author checks only; exact successor CI and independent editorial/leakage review pending.

## Knowledge Academy R7.2A.4 — Mixed Data Analysis closure
20 task-specific trilingual EXTRA and H1–H3 for PV2-MIX-PSD-01–20, including worked steps, verification, traps, alternatives, transfer and MCQ rationales. Explicit median-of-halves IQR convention, conditional probability denominator, percentage points, random sampling versus assignment and qualified causal inference. Mixed Data Analysis 20/20, Mixed Math 60/80, Mathematics EXTRA 737/849, Global EXTRA 1057/1169, individual hints 555/1169 based on prior inventory. Original question fields, IDs and keys unchanged. JVM count/transfer assertions added; browser fallback moved to GEO-01 (position 61). Author checks only; exact successor CI and independent editorial/leakage review pending.

## Knowledge Academy R7.2A.5A — Mixed Geometry pilot
10 task-specific trilingual EXTRA and H1–H3 for PV2-MIX-GEO-01–10. Original question fields, IDs and keys unchanged. Mixed Geometry 10/20, Mixed Math 70/80, Mathematics EXTRA 747/849, Global EXTRA 1067/1169 and individual hints 565/1169 based on prior inventory. Updated JVM and browser fallback assertions. Author checks only; exact SHA CI and independent editorial/leakage review pending.

## Knowledge Academy R7.2B.1 — Timed Mathematics pilot and Mixed fallback recovery
Mixed Math 80/80 reached by concurrent R7.2A.5 commit. Six original timed items PV2-TIMED-1-01–06 receive localized EXTRA and H1–H3; original fields preserved. Timed Math 6/44. Updated exact EXTRA and transfer assertions; moved stale fallback tests from covered Mixed item to uncovered Timed item 07. Author checks only; exact SHA CI and independent review pending.

## Knowledge Academy R7.2B.2 — Timed Mathematics expansion
Nine additional task-specific localized EXTRA and H1–H3 for PV2-TIMED-1-07–15. Timed 15/44; mathematics EXTRA 772/849; global EXTRA 1092/1169 and individual hints 590/1169 based on previous inventory. Original question fields and keys preserved. JVM main/transfer assertions and browser fallback updated. Author checks only; exact SHA CI and independent review pending.

## Knowledge Academy R7.2B.3–4 — Timed Module 1 closure and Module 2 expansion
Concurrent commit 174f8792 completed module 1 (22/22). Six additional task-specific trilingual EXTRA and H1–H3 for PV2-TIMED-2-01–06; timed total 28/44. Original fields and keys retained. Fixed stale JVM/browser fallback tests to target uncovered item 29. Global EXTRA 1105; author checks only, exact-SHA CI and independent review pending.

## R7.2B closure reconciliation
Concurrent commit 1c80546d4e9a6f0d09cf1d663d51c2fafdbc8369 completed Timed Math 44/44. Actual read of all 14 banks at that SHA: 1169 unique IDs, 1121 EXTRA/transfers, 619 trilingual H1–H3 sequences. Mathematics EXTRA 801/849; 48 missing in SAT Math. English 220/700. Browser fallback moved from covered timed item to uncovered SAT Math item 11. See RELEASE-1.0-GATES.md. Independent review and exact-SHA CI pending.

## Knowledge Academy R7.2C.1 — SAT Math algebra expansion
Timed closure at 1c80546d reached 44/44. Three original task-specific EXTRA and H1–H3 for R13-SM-011–013. Original question fields and keys unchanged. SAT EXTRA 15/60; global EXTRA 1124. Browser fallback moved to uncovered SAT item 15; JVM assertions updated. Exact-SHA CI and independent review pending.

## Knowledge Academy R7.4A.1 — Computer Science progressive teaching
Added individual trilingual H1–H3 to CS-001, CS-002, CS-003, CS-004, CS-005, CS-006, CS-007, CS-008, CS-009, CS-010, CS-011, CS-012, CS-013, CS-014, CS-015, CS-016, CS-017, CS-018, CS-019, CS-020. All other original question and EXTRA fields retained. CS individual hints 20/100. JVM existence/nonblank/distinct-depth assertions for every new sequence in three languages. No independent semantic acceptance claimed.

## Knowledge Academy R7.4A.2 — Computer Science progressive teaching
Added individual trilingual H1–H3 to CS-021, CS-022, CS-023, CS-024, CS-025, CS-026, CS-027, CS-028, CS-029, CS-030, CS-031, CS-032, CS-033, CS-034, CS-035, CS-036, CS-037, CS-038, CS-039, CS-040. All other original question and EXTRA fields retained. CS individual hints 40/100. JVM checks for nonblank and distinct levels in each locale. Independent review and exact-SHA CI pending.

## Knowledge Academy R7.4A.3 — Computer Science progressive teaching
Added individual trilingual H1–H3 to CS-041, CS-042, CS-043, CS-044, CS-045, CS-046, CS-047, CS-048, CS-049, CS-050, CS-051, CS-052, CS-053, CS-054, CS-055, CS-056, CS-057, CS-058, CS-059, CS-060. All other original question and EXTRA fields retained. CS individual hints 60/100. JVM checks for nonblank and distinct levels in each locale. Exact-SHA CI and independent review pending.

## Knowledge Academy R7.4A.4 — Computer Science progressive teaching
Individual trilingual H1–H3 for CS-061, CS-062, CS-063, CS-064, CS-065, CS-066, CS-067, CS-068, CS-069, CS-070, CS-071, CS-072, CS-073, CS-074, CS-075, CS-076, CS-077, CS-078, CS-079, CS-080. All other question/EXTRA fields retained. CS hints 80/100. JVM nonblank and distinct-depth assertions; independent review and exact-SHA CI pending.

## Knowledge Academy R7.4A.5 — Computer Science progressive teaching closure
Individual trilingual H1–H3 for CS-081, CS-082, CS-083, CS-084, CS-085, CS-086, CS-087, CS-088, CS-089, CS-090, CS-091, CS-092, CS-093, CS-094, CS-095, CS-096, CS-097, CS-098, CS-099, CS-100. All other question and EXTRA fields retained. CS 100/100: 900 localized hint texts. Full-bank JVM nonblank and distinct-depth assertions across all 100 questions and three locales. Existing near-duplicate skill items (e.g. CS-028/073 and CS-045/091) require independent semantic review; structural completion does not imply semantic uniqueness. Exact-SHA CI pending.
