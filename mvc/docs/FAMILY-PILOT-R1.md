# FAMILY-PILOT-R1 — controlled family learning pilot

Status: PROTOCOL AUTHORED / LEARNER RESULTS NOT COLLECTED. This is not a SAT score prediction or proof of learning effectiveness.

## Admission
- Record the exact deployed SHA and verify all relevant CI, including the 320 px mobile test and external resource links.
- Use two separate browser profiles or isolated browser contexts for the MVC learners; do not assume two tabs isolate cookies. For the static simulator use different local hero profiles. Verify that one learner's submissions and recall drafts never appear in the other profile.
- Keep all names, school identifiers, contact details, answers and score reports out of the public repository. Record only pseudonyms locally with parental supervision. Do not upload raw learner records into CI artifacts.
- Use RU/KK explanations as needed, but gradually increase English-language independent assessment.

## Proposed tracks
| Track | Starting point | Suggested schedule |
|---|---|---|
| Grade 6 foundation | Math Foundation + age-appropriate English Foundation | 20–30 min, 4 days/week |
| Grade 9 pre-SAT | Math Diagnostic + English Diagnostic; SAT Math and Reading & Writing according to gaps | 45–60 min, 4–5 days/week |

These schedules are defaults, adjustable by the family. Computer Science is enrichment, not a SAT section.

## Week 0: baseline
1. Record date, track, language, bank/version and unfamiliar questions attempted.
2. Record first unassisted responses separately from assisted practice; avoid revealing solutions during baseline.
3. For the older learner use an official Bluebook practice test if appropriate and feasible. For the younger learner use short, age-appropriate diagnostics instead; no requirement to complete a full SAT.
4. Identify 3–5 actionable gaps per learner. Do not infer SAT scores from internal percentages.
5. Freeze a small unseen transfer/diagnostic set; do not rehearse it during the pilot. If available questions are insufficient, label the measure insufficient, not mastered.

## Weeks 1–8
- Study one concept, solve a worked example, attempt a new problem independently, use H1–H3 only if needed, explain the concept from memory and complete a transfer problem.
- Use the existing review queue when available. Proposed retention checks at approximately days 1, 3, 7, 14 and 30 are a pilot protocol, not a claim that the software already implements those exact intervals.
- Each week review error categories and workload. Stop or shorten sessions if the child is fatigued; never treat XP as a grade.
- Keep Khan Academy (https://www.khanacademy.org/test-prep) as additional instruction and College Board Bluebook (https://satsuite.collegeboard.org/practice/bluebook) as external readiness evidence.

## Week 8: reassessment
Use fresh equivalent tasks without hints; compare baseline and follow-up only when the skills, difficulty and assessment conditions are comparable. For each target skill report independent correct/attempted, number of distinct unseen tasks, assisted attempts, delayed recall and unresolved misconceptions. Record external official practice scores separately if taken. Do not reuse the exact baseline form as the only follow-up.

## Local record template (no personal data in Git)
| Learner code | Date | Skill / bank | Independent correct / attempted | Assisted attempts | Delayed recall | Next action |
|---|---|---|---|---|---|---|
| G6-A or G9-B | | | | | | |

## Exit criteria
- Two isolated learner profiles confirmed; both can navigate, switch language and resume.
- At least one baseline and follow-up per learner with documented comparable conditions.
- At least three distinct independent tasks per assessed skill, or explicit insufficient-evidence status; this minimum is not proof of mastery.
- Parent and learner feedback on clarity, fatigue, localization and usefulness; no invented scores or outcomes.
- Report defects separately from pedagogical gaps; independent semantic review and canonical mastery migration remain separate release gates.
