# Knowledge Academy — MVC-R0

Java 21, Spring Boot 4.0.10, Spring MVC, Thymeleaf, Maven. First server-rendered vertical slice, independent of the existing static simulator. No React, WebFlux, DB, authentication or external AI.

Run from the repository root:
```sh
mvn -f mvc/pom.xml clean verify
java -jar mvc/target/knowledge-academy-mvc-0.1.0-SNAPSHOT.jar
```
Open http://localhost:8080. For a different port set PORT.

- GET / lists the 14 canonical banks (1,149 questions).
- GET /learn/{bank}/{number}?lang=ru renders a question; POST to the same route checks an answer on the server. ru/kk/en supported.
- Existing canonical JSON is packaged as private classpath data, not duplicated or publicly served. The existing simulator remains untouched and is still the full-featured local demo.
- Basic authored hint and post-answer explanation; no full EXTRA/Q/XP/history migration yet.
- Stateless public educational preview, not a secured exam or production student system. A submitted answer reveals the key. No persistent learner records.
- Fraction/decimal comparison mirrors the existing numerical tolerance; symbolic equivalence beyond this is not claimed.
- Startup validates canonical bank counts and unique IDs. Integration tests cover all banks, server checks, errors and non-public raw bank resources.

Next: MVC-R1 persistent learning history and per-profile migration, followed by full Q/EXTRA and gamification parity, then PostgreSQL and protected accounts. CI must pass before acceptance.

## MVC-R1–R2 — PostgreSQL and personal history

R0 was accepted on CI run 48487804594. Start PostgreSQL first: `docker compose -f mvc/compose.yaml up -d --wait`. Then run the Maven command above. PostgreSQL 16 is the CI database (no H2 fallback); Flyway V1 creates profile/attempt tables, Hibernate validates the schema. DB_URL, DB_USER and DB_PASSWORD configure the connection; local defaults are development-only. Canonical JSON remains the only question source.

Anonymous browser profiles: random 256-bit persistent cookie, only SHA-256 hash stored; HttpOnly/SameSite=Lax, enable ACADEMY_COOKIE_SECURE=true behind HTTPS. Session CSRF token required for writes, result lookup scoped to the learner, no-store on learner pages. No named accounts, password recovery, cross-device sync or legacy localStorage import yet. Clearing the cookie loses access to that history. No production deployment or minors' personal data until authentication, retention/deletion and privacy controls are implemented.

POST validates on server, locks the learner row, records immutable application-level attempt with a unique submission UUID, redirects 303 to an owner-scoped result. Identical replay returns the same attempt; conflicting replay returns 409. Partial unique PostgreSQL index enforces one first attempt per learner/question. History shows first score separately from retries and up to 20 recent attempts. Existing tests adapted to real HTTP + PostgreSQL; concurrent submission, replay, isolation and CSRF tests added. No Q/EXTRA parity or independent production security qualification claimed. Pending actual successor CI.

## MVC-R3.1–R3.4 — EXTRA migration

Post-attempt Java presentation model projects all 271 EXTRA lessons with localized concept, steps, verification, trap, alternative, choice rationale and transfer prompt. Only the owner-scoped existing attempt view receives this model. Visualization JS reuses the static simulator's 23 graph, 5 triangle and 21 trace renderers. Transfer solution is not embedded in the EXTRA model; checkTransfer is a separate server method (interactive route pending R3.5). No content duplication. Added exhaustive mapping test over all three languages. Candidate pending exact-SHA CI and interactive browser parity qualification.

## MVC-R3.5 — interactive transfer

Owner-scoped POST /learn/{bank}/{number}/transfer validates CSRF and parent attempt, checks the transfer answer separately, persists one immutable transfer per parent attempt (V2 migration), then redirects to the parent result. Identical replay is accepted; changed replay is rejected. Transfer result and solution are displayed only after its submission. Main first-score and attempt history are unchanged. Transfer correctness is conservative text/numeric matching, not proof of mastery; repeated main attempts may create new transfer attempts and are not independent assessment evidence. Added actual HTTP test for isolation/replay and score separation. Pending CI.

## MVC-R4.1–R4.5 — Q service foundation

Server-issued staged hints, persisted maximum pending depth per learner/question, consumed on accepted main attempt under the same learner row lock. Historical attempts retain null assistance. Three explanation styles persisted per learner. Error feedback uses authored choice rationale after submission; no inferred reasoning from a final answer. Current-bank recommendations use latest per-question outcome and prioritize same-skill errors/unseen tasks, then other errors/unseen tasks. Hint routes and mode writes require CSRF and browser ownership. Browser only renders returned text. Hints are voluntary; pending usage survives reload and may conservatively include activity from parallel tabs. Author hint content has not received independent leakage audit. This is not yet full static-simulator parity: adaptive difficulty, XP, spaced repetition and full mastery analytics remain later work. Added real HTTP checks, pending CI.

## MVC-R5.1–R5.3 / R5.5 — evidence and knowledge map

Server-side bank-scoped skill map across all 14 banks. Only known H0 first attempts count as independent; assisted and historical unknown are separate. Minimum 3 independent first attempts for an indication of progress, threshold 80%, not validated mastery. Same-skill recommendations preserve wrong-answer priority; otherwise adjust by one level within explicit comparable scales only (below 50% easier, 80%+ harder). No forced progression or SAT score. Read-only evidence projections do not retrieve answer text. R5.4 independent reserve assessment remains open: canonical bank has known duplicate stems and no independently qualified withheld reserve or exposure history. Ordinary unseen-by-attempt-ID recommendations are practice only. Added pure evidence/adaptation tests and HTTP map isolation; pending CI.

## MVC-R6–R7 — review and rewards

Read-only review projection from chronological known-assistance attempts across all banks. Intervals 1/3/7 elapsed days; early independent correct repeats do not postpone due dates, assisted or wrong attempts reset to 1 day. Unknown historical assistance excluded. Owner-scoped due queue at /review, no penalties. XP is derived, not mutable: +10 first correct, +5 one recovery per originally incorrect question, repeat or replay does not mint more; 50 XP per level, three achievements. Daily mission counts distinct main question IDs attempted on the server's Asia/Almaty calendar day; goal 5/10/15 persists via V4 with CSRF. XP and review do not count as independent mastery. New deterministic tests and HTTP tests, pending CI. No independent reserve assessment or full prior-simulator parity claimed.

## MVC deployment candidate — local two-container stack

The current catalog contains 1,301 practice IDs across 14 banks. To run the entire MVC stack without a host Java/Maven installation, use the new deployment-specific Compose file from the repository root (PowerShell):

```powershell
$env:DB_PASSWORD = "replace-with-a-strong-local-password"
docker compose -f mvc/compose.deploy.yaml up -d --build --wait --wait-timeout 180
```

Open http://127.0.0.1:8081 (or set ACADEMY_PORT). PostgreSQL is not published to the host. This stack uses a separate named volume from the existing database-only development compose file; it does not automatically migrate existing learner records. Stop without deleting data: `docker compose -f mvc/compose.deploy.yaml down`. Do not use down -v unless deletion is intentional. Set ACADEMY_COOKIE_SECURE=true only behind a correctly configured HTTPS endpoint. This is a local/SSH-tunnel evaluation candidate, not approval for public hosting, real student data or exam security. Image tags are not immutable digests. Docker smoke CI must pass on the exact commit. The Docker build packages the application; Maven verify and browser qualification remain mandatory separate CI gates.
