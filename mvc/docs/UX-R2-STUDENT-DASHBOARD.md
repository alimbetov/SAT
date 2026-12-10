# UX-R2 / UX-R3A — Student dashboard and next action

Candidate on existing trilingual branch. Dashboard uses the learner's existing browser-owned history, due review queue and tutor recommendations; no new tables, keys, or scoring changes. Precedence: due review, last valid attempt with incomplete transfer, recommended practice, recap, first math question. Junior/default begins Foundation; senior begins Math Diagnostic. These are entry heuristics, not validated grade assessment. Subject shortcuts are explicit starts, not per-subject resume. Unsubmitted drafts and exact scroll position are not persisted.

All 14 banks remain reachable via a disclosure. Daily mission, XP, review, history, labs and independent practice remain reachable. Three locales. Settings reuse the existing CSRF-protected tutor mode and add a home redirect. Result page puts feedback before explanation and recommendation after transfer; transfer shortcut is optional and never gates access.

Added Playwright journey: fresh mobile profile in all locales, senior/junior setting, submit, return and reopen unfinished transfer. Existing tests remain mandatory. No actual browser or student measurement claimed until exact-SHA evidence. UX-R3B progressive lesson player, UX-R4 contextual lab links, UX-R5 age-specific content, UX-R6 error recovery remain separate increments.
