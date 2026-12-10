# Release 1.0 — acceptance gates
Status: NOT ACCEPTED. Inventory baseline 1c80546d4e9a6f0d09cf1d663d51c2fafdbc8369. All 14 canonical banks inspected: 1169 unique IDs, 1121 EXTRA (concept present), 1121 transfer answers, 619 complete individual H1–H3 sequences (three nonblank EN/RU/KK entries). Counts measure structure, not correctness.

| Bank | IDs | EXTRA | H1–H3 |
|---|---:|---:|---:|
| Math Foundation | 40 | 40 | 40 |
| SAT Math | 60 | 12 | 10 |
| CS | 100 | 100 | 0 |
| Math Diagnostic | 120 | 120 | 0 |
| Algebra Drills | 100 | 100 | 100 |
| Advanced Math Drills | 180 | 180 | 20 |
| Data Analysis Drills | 140 | 140 | 100 |
| Geometry Drills | 80 | 80 | 0 |
| Mixed Math | 80 | 80 | 80 |
| Timed Math | 44 | 44 | 44 |
| English Foundation | 60 | 60 | 60 |
| SAT Reading & Writing | 60 | 60 | 60 |
| English Diagnostic | 80 | 80 | 80 |
| Diagnostic Pilot | 25 | 25 | 25 |
| Total | 1169 | 1121 | 619 |

## Required gates
| ID | Acceptance evidence | State |
|---|---|---|
| G1 Math | 849/849 EXTRA, checked keys/transfers | 801/849; 48 missing |
| G2 English | 700 original instructional IDs, skill/difficulty blueprint, EXTRA and hints | 220/700; 480 missing |
| G3 Teaching | 1649/1649 individual sequences, no direct key leakage before H4, transfer evidence | 619/1649; 1030 missing (550 existing + 480 new) |
| G4 Dedup | full-context and semantic review, cross-bank transfer/reserve exposure, preserve IDs/history through versioned migration | open |
| G5 Independent review | independent subject/language verdict per ID and content hash, remediation/re-review; no author self-certification | open |
| G6 Reserve | four disjoint internal full forms (176 Math + 216 R&W), withheld from learning, independent key/format/difficulty review, timed modules | open |
| G7 Pilot | consented age-appropriate baseline, unseen post-test and delayed retention; assistance and usability metrics; no personal data in git | open |
| G8 Public security | authenticated ownership, privacy/consent, retention/deletion, HTTPS, secrets, backups/recovery, abuse controls and security qualification | open; blocks public release |
| G9 CI | all required workflows pass on exact release SHA; retain evidence | pending |

Reserve is separate from 1649 instructional IDs. Four forms is an internal recommendation, not an official requirement. Timed Math is exposed learning practice, not reserve. No official SAT score guarantee or validated mastery. Family beta only locally with no identifiable learner data; public release requires G8.

## Duplicate candidate ledger
Four groups match normalized English stem + given + passage (NFKC, lowercase, whitespace collapsed):
- PV2-DR-ALG-linear_inequalities-1-06 / PV2-MIX-ALG-16
- PV2-DR-ADV-absolute_value-1-10 / PV2-DR-ADV-absolute_value-2-02
- R13-EF-025 / D1-EN-B1-03-Q2
- D1-EN-B1-02-Q4 / D1-EN-B1-04-Q5

Candidates only; review options, diagrams, source, intent and mathematical equivalence before any change. No duplicate IDs. No automatic deletion. Release requires all applicable gates and recorded decision; green CI does not imply independent academic acceptance.
