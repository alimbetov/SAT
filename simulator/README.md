# SAT Training Simulator — Family MVP

## Current family launch

The current shared bank has 1,301 IDs in 14 JSON files: 849 math, 352 English (including 120 SAT R&W), 100 school CS. All 1,301 have structured trilingual explanations, worked steps, three progressive hints and transfer exercises; 452 have mnemonic and recall fields. These are structural counts, not independent academic acceptance. The 50 hero IDs and the existing localStorage key remain unchanged. Grade 6 and 9 optional routes recommend existing banks and choose the explanation style; they do not restrict the catalog or assert a fully grade-aligned curriculum. The BLUEPRINTS bank is not imported in this release.

From the root of the SAT repository:

```sh
docker compose -f simulator/compose.yaml up -d --build --force-recreate --wait
```

Open http://localhost:8080/simulator/ and hard-refresh if an older page is cached. Select a different hero per child. Select Grade 6 Foundation or Grade 9 SAT Bridge and the explanation language. Existing progress is retained only at the same browser origin, provided browser data is not cleared. No password or cross-device synchronization. Do not enter identifying student information or use as a protected exam.

Optional trusted private home LAN only: set SAT_BIND to the computer's LAN address (and optionally SAT_PORT), recreate the container and open that address from a device on the same network. Restrict firewall access to the home network; do not forward the port on a router or expose it to the Internet. Each device/browser/origin has its own progress. The default binds only to loopback.

The earlier R1–R8 sections below are historical snapshots, not current inventory. Exact-commit CI and family usability review are required before labeling this release accepted.

## FAMILY-UX-R1 — hero dashboard candidate

Rollback reference: b404a6fe4905afd3de0cfe560fd395a992794ca9 (51/51 browser tests on that commit). Updated hero selection cards show actual local XP/level and attempted-question progress; no external images, new profile IDs or storage keys. The student dashboard adds direct continue, review and statistics navigation, plus five non-overlapping bank groups: mathematics 784, SAT Math/R&W 180, English foundation/diagnostic 212, CS 100, mixed diagnostic 25. These are navigation groups, not new subject inventory or grade-level qualification. The existing bank selector, learning routes, lesson player, scoring, H1–H3, review logic and local progress remain available. New dashboard controls localized KK/RU/EN; login remains Russian as before. Responsive CSS supports the existing light/dark system theme. New browser cases cover group conservation, navigation, actual profile XP, storage continuity and narrow mobile width. Candidate pending exact-SHA CI and real learner usability review.

## FAMILY-UX-R2 — knowledge map candidate

The optional Knowledge map loads and validates the current 14 canonical banks only when opened, checks count and global ID uniqueness, and retains metadata (bank, question ID, raw skill, position) in page memory. The bank selector and skill search show per-bank skill groups, first-attempt coverage and independent first-answer evidence separately from assisted and unknown history. Practice opens an unseen question first, then a known error, otherwise the first item of the group. Map actions do not award points or create attempts. No canonical skill merging or semantic mastery qualification is claimed. A failed bank fetch blocks the complete map, not ordinary practice, and can be retried. Existing bank files, profile IDs, storage key and scoring are unchanged. New controls are localized KK/RU/EN; original raw skill names remain as source metadata. Two new browser scenarios cover conservation, navigation, isolation, mobile layout and failed-load recovery. Pending exact-SHA CI.

## FAMILY-UX-R3/R4 — Memory Studio and STEM catalog candidate

The optional shared catalog loads the existing 14 canonical banks, retains only metadata, authored memory fields and authored model definitions, and verifies global IDs. Memory Studio lists 452 trilingual mnemonic/recall pairs and uses the existing reviewPlan across all 1,301 questions for due/upcoming queues. Opening a review retries the existing question without adding a history event or XP until an actual answer. Memory previews and question-specific models require a prior answer in the active profile; this is a UI teaching rule, not a security boundary. STEM catalog links the existing 23 graph, 21 trace and 5 triangle models and exposes the two existing standalone fraction/equation labs. No new authored models or questions. Lists are paginated, localized, filterable by bank and share the retryable catalog fetch. Existing scoring, profiles, storage and bank files are unchanged. New browser tests cover memory inventory, scheduled review, profile isolation, model counts and free labs. Exact-SHA CI pending.

## FAMILY-UX-R4B/C, R5A, R6A — free STEM, hero stages, family analytics candidate

Six standalone experiments added to the existing fraction/equation labs: configurable quadratic function and real roots, exact enumeration of 36 ordered fair-dice outcomes, five-value descriptive statistics, bubble-sort trace, binary-search trace (including absent targets), and LIFO/FIFO comparison. Eight free labs and 49 previously authored question models remain separate. No evaluation of arbitrary code, no XP or learning-history writes from labs. Hero stages use existing XP thresholds 0/100/300/1000 only; no new rewards or changes to XP. Family analytics is a read-only local selector over the existing heroes, showing first answers, independent versus assisted/unknown evidence and seven calendar days of activity. It is not a protected parent account, cross-device report or SAT score. Added localized controls and two browser scenarios. The bank and profile storage are unchanged. Exact-SHA CI and real learner review remain required.

## FAMILY-RELEASE-R7 — stabilization candidate

Feature freeze; previous qualified baseline 131c0c367295cd8f71d8d2f1db95ea18a5a3c983, 59/59 browser tests (run 48569081016). The login screen now has a private, local JSON backup for all hero profiles (history, answers, settings, pending hints and saved recall drafts). Download before browser cleanup or migration to another device. Restore validates version and profile data before explicit whole-store replacement; cancel, malformed files and storage failures do not overwrite the current store. No automatic merge or cross-device sync; do not use concurrently in multiple tabs. Keep a separate copy before restoring and protect files containing learner history. The bank is not part of the progress backup. Limits: 10 MiB input file, browser storage quota, supported v1 data format. The backup is not encrypted and does not prove academic authenticity. Login and backup controls remain Russian. Three additional browser tests exercise round-trip, rejected files and storage failure, and 15 viewport/language combinations. Exact-SHA qualification and actual family pilot pending.

## Historical R1 documentation

## Local launch

From the repository root, run:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Open http://127.0.0.1:8080/simulator/ in the same machine's browser. The HTML must be served over HTTP, not opened as a local file. This is a local demo, not a hosted service.

- 50 Avengers/Marvel-themed demonstration profiles; fixed IDs, no passwords.
- Four R13 banks, 200 candidate questions, with independent local browser progress per hero.
- First-attempt accuracy is not overwritten by retries. Latest answers, attempt history, today's activity, skill-level misses and a local leaderboard are available.
- Suggested weak-skill practice prioritizes an unanswered item in a skill with prior errors, then an incorrectly answered item; this is a heuristic, not a psychometrically validated diagnosis.
- Self-reviewed mathematical equivalence is not an automatic correct answer. No official SAT score is produced.
- Progress is localStorage only, not server authentication, not synchronized between devices. Anyone with access to the browser can select another profile. Do not use for high-stakes assessments or personal student data. The source banks expose answer keys.
- Syntax and seven isolated logic checks passed on c2cb79e5f3c8e966b8d11da92b797bd71b8ad615; browser end-to-end and CI qualification remain pending.

## Bank adequacy review

As documented: historical Practice V2 624 math questions and Diagnostic D1 225 questions (125 math, 100 English). R13 files read directly: 40 Math Foundation, 60 SAT Math, 40 English Foundation, 60 SAT R&W. Total nominal inventory 1049, not a verified deduplicated total; 200 are currently available in the simulator. Exclude localized pilot and control exercises from this sum.

Official reference: https://satsuite.collegeboard.org/sat/whats-on-the-test/structure — 44 Math and 54 R&W, 70 and 64 minutes respectively; each section is two modules with second-stage adaptation.
Math: https://satsuite.collegeboard.org/k12-educators/about/alignment/math
R&W: https://satsuite.collegeboard.org/k12-educators/about/alignment/reading

R13 matches the broad domain distribution, but 60 Math and 60 R&W yield at most one disjoint full form. Math items are all constructed response, 49 L3 and 11 L4 by provisional internal labels; R&W has no validated difficulty tiers and only three quantitative evidence items, expressed as text rather than authentic graphics. R13 contains 40/200 transfer exercises. Independent review, cross-bank deduplication, canonical integration, and actual CI acceptance remain open.

Recommendation: qualify R13 first and import reviewed historical material, then prioritize original R&W passages with stronger distractors, charts, literary/scientific/humanities texts and difficulty tiers; Math needs graphical reasoning, two-variable inequalities, experiments/observational studies, variability, and realistic mixed-format tasks. Reserve at least four disjoint full-length internal mock forms (176 Math + 216 R&W) outside instructional practice. This is an engineering target, not a College Board requirement. Use official Bluebook practice for external calibration, not a raw-to-scaled score conversion: https://satsuite.collegeboard.org/practice/bluebook .

Next: R1.1 browser E2E isolation and scoring tests, Docker serving, canonical reviewed-bank import, R13.5 pedagogical qualification, then R14 targeted R&W expansion.

## Docker launch (R1.2)

From the repository root:

```sh
docker compose -f simulator/compose.yaml up --build -d
```

Open http://127.0.0.1:8080/simulator/ . Stop with:

```sh
docker compose -f simulator/compose.yaml down
```

The image serves only the simulator and four R13 banks, runs as UID/GID 10001, and Compose binds to loopback with read-only filesystem and dropped capabilities. This is not a public hosting configuration. Browser progress remains local to the same origin.

## R1.1 qualification

The Playwright suite `simulator/tests/test_browser.py` exercises 50 profile entries, filters, isolation/reload/reset, retries and first-score invariance, self-review scoring, four banks and three languages, mobile layout, and HTTP bank failure/recovery. The workflow `.github/workflows/sat-simulator.yml` builds and serves the Docker image before running these checks. Actual green CI acceptance is required; the existence of tests does not prove execution.

Local browser test (with server already running):

```sh
python -m pip install playwright==1.51.0
python -m playwright install chromium
python simulator/tests/test_browser.py
```

## Expanded subject inventory (current)

The previous 200-item R13-only inventory above describes the earlier version. The simulator now exposes **504 candidate questions in eight banks**: 200 R13, 120 D1 Math, 80 D1 English, 80 Practice V2 Math mixed items, and 24 Computer Science questions (12 each suggested for grades 6 and 9). Computer science is school enrichment, not a section of SAT. Its stems, MCQ choices and explanations have KK/RU/EN versions, pending independent review. Historical imported banks are English only and labeled accordingly, with source path and blob provenance. Exact source-key mapping is not independent content qualification. Raw LaTeX in some historical questions is displayed as text until a formula renderer is implemented.

Nominal historical inventory 849: 280 imported; 569 remain (500 drills, 44 timed items, 25 diagnostic pilot questions). Nominal total with new CS: 1073, not semantically deduplicated. All 504 questions are wired into the UI and Docker image definition; runtime CI acceptance is separate. The localStorage key and existing profile/question IDs remain unchanged.

## Historical import R1–R3

All nominal 849 historical questions are now wired into the simulator as candidate practice, plus 200 R13 and 24 CS = 1073. Added four drill banks (500), timed practice (44), diagnostic pilot (25). Most legacy explanations are English (some mixed-language); pilot explanations are Russian. No semantic uniqueness or independent correctness claim. Timed practice is not a protected exam reserve. Source IDs/provenance and existing storage keys preserved.

## CS R4.1

Computer Science expanded from 24 to 36 items (18 per suggested grade 6/9); 12 new items carry EXTRA lessons in KK/RU/EN. Total connected inventory: 1085 = 849 historical + 200 R13 + 36 CS. The original 1073 inventory was fully imported before this expansion. Counts denote candidate items, not independently qualified or semantically deduplicated items.

## R8.1–R8.2 — EXTRA quality engineering

14 connected candidate banks, 1,149 IDs; 100 school informatics items (50 per suggested grade 6/9), all with KK/RU/EN EXTRA. R8.1 closed CS-005–CS-024; R8.2 adds CS-061–CS-100 with 32 numeric tasks and 8 MCQs. All 1,109 prior question IDs are retained; total structured EXTRA = 153. The validator checks 64 fixed numeric main/transfer references for the new items; actual CI and independent linguistic/pedagogical review are separate. CS is school enrichment, not official SAT coverage.

R8.3A: migrated ten existing D1 questions (ADV-01 equivalent expressions and ADV-02 quadratics) to trilingual EXTRA with all four distractor rationales, four interactive graphs and transfer exercises. Math Diagnostic EXTRA now 17/125 including five pilot items. Total EXTRA 163/1,149. R8.2 wording cleanup localizes explanatory step prose; identifiers/keys unchanged. Independent review and successor CI acceptance remain separate.

R8.3B1: 15 additional D1 Advanced Math items (ADV-03 polynomial, ADV-04 exponential, ADV-05 rational), each with full EXTRA and transfer. 27/120 D1 Math plus 5 pilot = 32/125 diagnostic EXTRA. Global EXTRA 178/1,149. Keys and original records retained. Candidate, pending actual successor CI and independent review.

R8.3B2: 19 further diagnostic lessons (radicals, absolute value, nonlinear functions and nonlinear systems); seven additional exact quadratic/line graph models. Advanced Math Diagnostic 45/45 EXTRA; all Math Diagnostic 51/125 including pilot. Global EXTRA 197/1,149. Existing questions/keys retained. Candidate pending actual CI and independent review.

R8.3C: 20 Algebra Diagnostic items (ALG-02–05) migrated with individual EXTRA, 80 distractor rationales and five interactive line/system graph models. Algebra Diagnostic 25/25 including five pilot. Math Diagnostic 71/125, global EXTRA 217/1,149. Candidate; CI and independent review pending.

R8.3D1: 15 D1 PSD lessons (ratio/rate/unit conversion, percentages, one-variable statistics) migrated to individualized trilingual EXTRA; Math Diagnostic 86/125 including pilot; global EXTRA 232/1,149. Candidate, successor CI and independent review pending.

R8.3D2: 10 additional diagnostic EXTRA (two-variable models and probability), 3 interactive linear graphs. PSD 25/35; Math Diagnostic 96/125 including pilot; global EXTRA 242/1,149. Candidate pending CI and independent review.

R8.3D3: 10 additional EXTRA diagnostic lessons on sampling/inference and causal study design. PSD Diagnostic 35/35; Math Diagnostic 106/125 including pilot; global EXTRA 252/1,149. Original questions and keys retained. Candidate pending successor CI and independent content review.

R8.3E: migrated remaining 19 geometry diagnostic items (angles, area/volume, right triangles, circles); four additional interactive triangle models. Math Diagnostic full EXTRA 125/125 (120 D1 + 5 pilot); global EXTRA 271/1,149. Original questions, answer keys and earlier lessons retained. Candidate pending exact-SHA CI and independent review.

## SCHOOL-UI-R1 — Knowledge Academy (school interface)

Responsive question-first layout; existing 50 local demo profiles and all 14 banks retained. Three subject shortcuts, selectable daily goal (5/10/15 distinct questions attempted today across banks, including honest mistakes), personal XP/levels and three noncompetitive achievements. XP derived from existing history: +10 for first correct, +5 once per corrected initially incorrect question; repeated attempts and manual self-review do not create extra XP. No streak penalties, purchases, timers, or external assets. Optional existing local leaderboard remains collapsed; not an SAT score. New academy controls and answer-choice feedback localized KK/RU/EN; some legacy dashboard strings remain Russian. Profile-specific goal persists under existing localStorage key; scores/history schema and answer keys unchanged. Browser tests cover isolation/reload/reset, retry/self-review idempotence, localization, subject shortcuts and mobile overflow. Candidate pending actual CI and independent learner usability review.

## SCHOOL-UI-R4A — Q learning companion

Local deterministic helper integrated into each question: opt-in authored EXTRA hint (when available in the selected language), otherwise a clearly identified general subject-specific starting strategy. Post-answer messages distinguish correct, mismatched and manual self-review results; explicit review and retry actions; next-question selection prioritizes unresolved errors in the same skill, then unattempted same-skill items, other unresolved errors and other unattempted items in the current bank. No external AI or network calls, no free-form chat, no new answer keys, no XP or history changes from viewing hints/recommendations. New companion UI localized KK/RU/EN. Existing authored hints are reused and not independently qualified for answer leakage. Added tests for hint/retry/recovery, fallback/localization/profile isolation, deterministic recommendation priorities. Candidate pending successor CI and independent usability review.

## SCHOOL-UI-R4B–R4C — Socratic hints and evidence-based error feedback

Three optional hint stages: identify given/goal, choose method (reuse authored EXTRA hint or explicitly general strategy), verify. Persist maximum revealed stage per pending attempt across reload; legacy EXTRA hint also counts as assistance. Store assistance (0–3) on new attempt history and latest answer; old histories remain readable, existing XP/first score unchanged. Selected-choice rationale shown only after submission; constructed responses without step evidence are explicitly unclassified, manual equivalence not automatic verification. No answer/explanation fields used by pre-answer hint engine; existing authored hints are still candidate content and require independent leakage audit. Tests cover stage persistence, legacy history, error evidence and localization. No question-bank changes.

## SCHOOL-UI-R4D–R4G — learning evidence, adaptive recommendation, review and age style

Current-bank per-skill evidence separates known unassisted first attempts, assisted first attempts, legacy unknowns. Minimum 3 independent first attempts before adapting within comparable explicit difficulty scales (L1–L5 or Easy/Medium/Hard/750–800); 80%+ suggests one step harder, below 50% one easier, otherwise same; missing labels use existing recommendation. This is a heuristic, not validated mastery or SAT scoring. Review schedule uses recorded new attempts only: 1/3/7 elapsed days after unassisted correct attempts at due dates; early successful repeats do not extend due date, wrong/assisted reset to one day. Manual self-review excluded from review queue. Review is voluntary, current bank only, no reminders or penalties. Age styles standard/grades 6–8/grades 9–11 change general Socratic prompts; no grade-based content filtering or rewriting of authored explanations. Existing first-score and XP semantics unchanged. Four new tests cover evidence, adaptive scale and threshold, review schedule and age persistence. Candidate pending actual CI and independent learning validation.
