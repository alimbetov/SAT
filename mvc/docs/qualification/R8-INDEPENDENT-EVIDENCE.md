# R8.0 — Independent semantic evidence registry

Inventory derives from the 14 canonical sources rather than fixed progress figures. Run:

    python scripts/qualify_independent_bank.py --self-test
    python scripts/qualify_independent_bank.py --output independent-inventory.json

The generated inventory records per-question SHA-256 over the complete canonical question object (sorted JSON keys, UTF-8, no insignificant whitespace), bank, authored EXTRA and localized H1–H3 presence. A changed answer, translation, hint, transfer or metadata conservatively invalidates previous evidence. Formatting-only key order changes do not.

Review protocol: give a qualified independent reviewer a blinded question without answer, rationale or hints; record their solution first. Then reveal the authored content and check correctness, uniqueness, all three languages, option rationale, transfer, hint leakage, difficulty and semantic family. No acceptance for missing content or unresolved disagreements. Record only evidence references and pseudonymous reviewer identifier; keep signed evidence and identity in a controlled store. The program checks evidence declarations, not identity, signature, independent reasoning or translation quality. Existing ALL-SUBJECTS author/secondary reviews are historical inputs, not accepted independent evidence.

Ledger fields: question_id, content_sha256, reviewer_ref, evidence_ref, blind_attempt_ref, reviewed_at, independent_reviewer_attested, verdict (ACCEPTED/REJECTED), checks (all nine boolean fields as defined in the script). One current record per question; retain historical signed evidence separately. Only records matching current hashes can be RECORDED_ACCEPTANCE; others are PENDING, STALE, or REJECTED. Empty ledger is deliberate.

Normal CI validates bookkeeping and produces an inventory without claiming full acceptance. Explicit release gate: python scripts/qualify_independent_bank.py --require-complete. This is expected to fail until 1649 items, authored EXTRA and individual hints, and current recorded evidence for every item exist. Manual verification of evidence remains mandatory before release.
