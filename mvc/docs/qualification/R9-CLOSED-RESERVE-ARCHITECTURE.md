# R9.0 — closed reserve architecture candidate

Existing reserve-r1: 12 author-candidate items (6 math, 6 CS), classpath source JSON, anonymous learner exposure tracking (V5), no hints, isolated from XP. Its keys and prompts exist in the source repository; it cannot serve as a genuinely withheld production reserve. Treat it as exposed demonstration content. Do not migrate it into the closed reserve or claim calibrated SAT performance.

## Target separation

Training corpus (canonical JSON + static simulator) and assessment corpus (restricted database/import artifact) must have distinct IDs, versions, semantic family identifiers and content hashes. Do not put production prompts or answer keys in Git, static files, browser bundles, public build artifacts, application logs or review exports. Access-controlled authoring and two-person approval; import immutable published versions through a restricted operator workflow, not learner endpoints.

Proposed model: reserve_item_version (opaque ID, version, subject/domain/skill, difficulty, semantic_family, content_hash, status); reserve_prompt and reserve_key (separate access path); assessment_form_version (blueprint/version); assessment_session (owner, form, state, assigned modules); assessment_assignment (session, item version, position); exposure_ledger (learner, family, first issued timestamp); assessment_response (assignment, idempotency key, submitted answer, score). Retain issued version through edits, enforce uniqueness on assignment and response, do not silently replace issued items.

Issuance transaction: verify owner and published form; lock learner/session; exclude previously exposed families including training/transfer matches; select eligible questions; persist assignments and exposure before returning prompts. If insufficient eligible items, fail closed; never substitute known training tasks. Resume unanswered assignment without issuing a new item. No score or key exposure before submission and configured form completion. Keep raw keys outside client DTOs and logs. Separate roles for author/reviewer/operator/learner.

## Release gates

Independent reviewer evidence bound to exact item hash; semantic family collision review against every training question and transfer; no answer leakage tests including static assets, source/build artifacts and HTTP responses; access/CSRF/owner/replay/concurrent issuance tests on PostgreSQL; exhaustion and recovery tests; stable version replay; audit and retention policy. Pilot with anonymous or appropriately consented participants only. Exam adaptation, difficulty calibration and score interpretation require separate validated evidence. No production reserve data or deployment in this increment.

## Implementation sequence

R9.1 private storage/import and immutable versions; R9.2 family/exposure-aware transactional issuance; R9.3 assessment form and module transitions; R9.4 independent qualification and leakage/security tests; R9.5 calibration and field pilot. Keep current 12-item demo clearly labeled unqualified until replacement.
