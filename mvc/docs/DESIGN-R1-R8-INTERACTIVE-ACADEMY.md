# Knowledge Academy Design Roadmap — DESIGN-R1–R8

Baseline: existing MVC and Simulator have answer-first UX, tutor, progress, knowledge map and review features. Preserve their semantics, IDs, answers and scoring. This commit implements DESIGN-R1 visual token alignment and DESIGN-R2/R3 pilot, not the full roadmap.

| Increment | Scope | State |
|---|---|---|
| R1 | Shared semantic palette, typography/spacing continuity, light/dark, focus | Implemented candidate |
| R2 | Visible solve/review/practice sequence, post-answer memory/recall disclosure | Pilot |
| R3 | Curated visual anchors EF-007, 023, 096, 099 | Pilot |
| R4 | Knowledge Galaxy atop existing evidence-first map; verified prerequisite edges | Planned |
| R5 | Memory Studio with persistent review state, recall evidence, scheduling | Planned |
| R6 | Junior/Senior layouts respecting existing tutor modes | Planned |
| R7 | Mobile 320/390/768 plus desktop, long RU/KK/EN content | Planned qualification |
| R8 | Keyboard navigation, contrast, screen reader, actual browser acceptance | Planned qualification |

Memory and recall UI is post-answer only. Opening recall collapses the memory anchor; the textarea is an ungraded, non-persistent draft, not a mastery event. Existing H1–H4/transfer and evidence accounting are unchanged. Diagram examples are curated by exact ID and localized labels; no arbitrary generated HTML. Simulator remains single-file, therefore shared CSS/JS is duplicated intentionally; future refactor should add automated parity check or build pipeline. The lesson path describes workflow, not mastery. MVC third step corresponds to a submitted transfer; Simulator remains in review until a future actual transfer submission implementation. No external images, assets, or dependencies.

Acceptance: exact SHA browser and MVC tests, narrow viewport, no memory card before answer, no H4 leak, RU/KK/EN, preserved question count and progress, dark and light contrast and keyboard audit. Full accessibility and browser visual review not claimed until executed. Content development proceeds in parallel.

## DESIGN-R2.1 / R3.1
20 curated visual anchors (4 existing + 16 new) bound to admitted question IDs with localized labels and existing mnemonic/recall content. Simulator now has the same progressive step player as MVC; post-answer DOM cleared when moving to an unanswered question. Memory and recall panels mutually collapse. Added narrow 320px browser cases and keyboard disclosure; no scoring or content changes. Added executable cross-runtime parity and inventory checks. R1/R7/R8 acceptance remains pending actual exact-SHA browser and accessibility evidence. R5 persistent recall remains open. 20 cards are not 20 independently qualified pedagogical results.

## DESIGN-R3.2 / R5.1A / R6.1A
50 curated visual cards (20 + 30), still bound to canonical IDs. Add explicit save/delete for ungraded recall drafts (2,000 chars), scoped by browser learner or demo profile, question ID and locale. MVC device-local storage only; Simulator uses its existing profile store and reset lifecycle. No server persistence, no automatic grading, no effect on independent evidence, XP or review scheduling. Existing 1/3/7-day review engine remains authoritative; do not duplicate it. Junior mode presents larger stacked cards; senior keeps compact comparisons. These are pilot layout adaptations, not age-calibrated pedagogy. Tests for reload/delete and parity updated. R5.1B server-side recall ownership, retention and deletion remain open; R7/R8 actual browser/a11y acceptance pending.

## DESIGN-R5.1B.1 — server recall draft and Memory Studio hub
PostgreSQL V7 adds one draft per learner/question/locale, anchored to an owned completed attempt. Writes require existing learner cookie and CSRF; canonical bank, number, ID and recall availability validated. Explicit save/replace/delete; no grading or review schedule mutation. Memory Studio lists latest 100 owned drafts with resume links and existing review queue count. MVC no longer writes recall drafts to localStorage; historical local drafts are not automatically uploaded or erased. Simulator remains device-local. No account login or cross-device synchronization; browser learner cookie remains identity boundary. Explicit deletion supported; automatic retention and historical local draft migration remain open. No new evidence semantics. PostgreSQL/HTTP/browser CI pending.

## DESIGN-R4.1 / R4.2A / R4.3A
MVC `/galaxy` adds three curated four-node routes (math, English, CS), linked from home and full skill map. Canonical bank+skill references validated at service creation; advisory reasons are trilingual. Native links and subject filter work without JS; no locked topics, no manufactured prerequisites or mastery claims. Recommendations use the existing evidence projection and preserve scheduled-review priority. Low sample sizes are explicitly insufficient; one-item topics cannot become mastery-qualified by repeating the same item. Twelve nodes and nine adjacent advisory links are author candidates, not independently validated prerequisites. Full map remains the existing `/knowledge`. Browser and HTTP qualification added, pending. Simulator parity for Galaxy, larger graph taxonomy, independent review of edges and full accessibility remain open.

## DESIGN-R4.2B / SKILL-COVERAGE-R1
15 advisory routes, 60 unique bank+skill nodes and 45 adjacent advisory links. Subject filters include all five routes per subject. A visible warning marks groups below three questions. Raw skill labels are not normalized pedagogical concepts; count thresholds are diagnostic, not mastery evidence. No changes to questions, keys, scoring or review scheduling. A subsequent increment must normalize aliases/cross-bank overlap, then author gap-filling practice. Full browser/independent qualification, Simulator Galaxy and visual library expansion remain open.
