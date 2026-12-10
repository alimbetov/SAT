#!/usr/bin/env python3
"""R8.0: inventory and independent-review evidence bookkeeping, not expert approval."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "ru", "kk")
CHECKS = ("blind_solution", "answer_correct", "unique_answer", "translation",
          "rationale", "transfer", "hint_leakage", "difficulty", "semantic_uniqueness")
TARGET = 1649

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def fingerprint(item):
    data = json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def localized(value):
    return isinstance(value, dict) and all(isinstance(value.get(l), str) and value[l].strip() for l in LANGS)

def inventory(root):
    html = (root / "simulator/index.html").read_text(encoding="utf-8")
    source = re.search(r"const sources=({[\s\S]*?});", html)
    require(source is not None, "missing canonical registry")
    entries = re.findall(r'(\w+):\["([^"]+)","([^"]+\.json)",\s*(\d+)\]', source.group(1))
    require(len(entries) == 14, "canonical bank count")
    require(len({e[0] for e in entries}) == len(entries), "duplicate bank")
    require(len({e[2] for e in entries}) == len(entries), "duplicate bank file")
    items = {}
    for code, _, filename, count in entries:
        rows = load_json(root / "practice/question_bank" / filename)["questions"]
        require(len(rows) == int(count), "count mismatch: " + code)
        for item in rows:
            tag = item["id"]
            require(isinstance(tag, str) and tag.strip() and tag not in items, "invalid or duplicate ID")
            p = item.get("pedagogy") or {}
            extra = p.get("version") == "extra/1"
            hints = p.get("progressive_hints")
            authored = extra and isinstance(hints, list) and len(hints) == 3 and all(localized(h) for h in hints)
            items[tag] = {"bank": code, "content_sha256": fingerprint(item),
                          "extra": extra, "individual_hints": bool(authored)}
    return items

def qualify(items, ledger):
    require(ledger.get("schema_version") == "independent-review/1", "ledger schema")
    records = ledger.get("records")
    require(isinstance(records, list), "records must be a list")
    by_id = {}
    for r in records:
        require(isinstance(r, dict), "record must be object")
        tag = r.get("question_id")
        require(isinstance(tag, str) and tag in items and tag not in by_id, "unknown or duplicate review ID")
        by_id[tag] = r
        digest = r.get("content_sha256")
        require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest), "invalid content digest")
        require(r.get("verdict") in ("ACCEPTED", "REJECTED"), "invalid verdict")
        for key in ("reviewer_ref", "evidence_ref", "blind_attempt_ref", "reviewed_at"):
            require(isinstance(r.get(key), str) and r[key].strip(), "missing " + key)
        require(r.get("independent_reviewer_attested") is True, "independent attestation missing")
        checks = r.get("checks")
        require(isinstance(checks, dict) and set(checks) == set(CHECKS), "incomplete checks")
        require(all(type(v) is bool for v in checks.values()), "checks must be booleans")
        if r["verdict"] == "ACCEPTED":
            require(all(checks.values()), "accepted review has failed check")
    states = {}
    for tag, item in items.items():
        r = by_id.get(tag)
        if r is None:
            state = "PENDING"
        elif r["content_sha256"] != item["content_sha256"]:
            state = "STALE"
        elif r["verdict"] == "REJECTED":
            state = "REJECTED"
        else:
            state = "RECORDED_ACCEPTANCE"
        states[tag] = state
    return states

def report(items, states):
    banks = {}
    for tag, item in items.items():
        m = banks.setdefault(item["bank"], Counter())
        m["questions"] += 1
        m["extra"] += int(item["extra"])
        m["individual_hints"] += int(item["individual_hints"])
        m[states[tag]] += 1
    totals = Counter()
    for m in banks.values():
        totals.update(m)
    return {"target_learning_bank": TARGET, "totals": dict(totals), "banks": banks,
            "items": {tag: {**item, "review_state": states[tag]} for tag, item in sorted(items.items())},
            "limitation": "Recorded acceptance is an evidence declaration, not automated verification of reviewer identity or correctness."}

def self_test():
    import copy
    a = {"id": "A", "answer": "2"}
    b = {"id": "B", "answer": "3"}
    items = {"A": {"content_sha256": fingerprint(a)}, "B": {"content_sha256": fingerprint(b)}}
    ledger = {"schema_version": "independent-review/1", "records": []}
    require(qualify(items, ledger) == {"A": "PENDING", "B": "PENDING"}, "empty ledger")
    row = {"question_id": "A", "content_sha256": fingerprint(a), "verdict": "ACCEPTED",
           "reviewer_ref": "test-reviewer", "evidence_ref": "test-evidence",
           "blind_attempt_ref": "test-blind-attempt", "reviewed_at": "2026-01-01",
           "independent_reviewer_attested": True, "checks": dict.fromkeys(CHECKS, True)}
    ledger["records"] = [row]
    require(qualify(items, ledger)["A"] == "RECORDED_ACCEPTANCE", "valid record")
    changed = copy.deepcopy(items)
    changed["A"]["content_sha256"] = fingerprint({"id": "A", "answer": "4"})
    require(qualify(changed, ledger)["A"] == "STALE", "changed content")
    require(fingerprint(a) == fingerprint({"answer": "2", "id": "A"}), "stable ordering")
    for mutate in (
        lambda x: x["records"].append(copy.deepcopy(row)),
        lambda x: x["records"][0].update(question_id="UNKNOWN"),
        lambda x: x["records"][0].update(independent_reviewer_attested=False),
        lambda x: x["records"][0]["checks"].update(answer_correct=False),
        lambda x: x["records"][0].update(evidence_ref=""),
        lambda x: x["records"][0].update(content_sha256="bad"),
    ):
        invalid = copy.deepcopy(ledger)
        mutate(invalid)
        try:
            qualify(items, invalid)
        except ValueError:
            continue
        raise AssertionError("invalid evidence accepted")
    rejected = copy.deepcopy(ledger)
    rejected["records"][0]["verdict"] = "REJECTED"
    rejected["records"][0]["checks"]["answer_correct"] = False
    require(qualify(items, rejected)["A"] == "REJECTED", "rejected record")
    print("PASS: 11 evidence bookkeeping assertions; synthetic fixture only")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=ROOT / "mvc/docs/qualification/independent-review.json")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-complete", action="store_true", help="Fail unless full target and all current items accepted")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    items = inventory(ROOT)
    states = qualify(items, load_json(args.ledger))
    result = report(items, states)
    print(json.dumps(result["totals"], sort_keys=True))
    print(result["limitation"])
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.require_complete:
        require(len(items) == TARGET, "target inventory incomplete")
        require(all(x["extra"] and x["individual_hints"] for x in items.values()), "pedagogical closure incomplete")
        require(all(s == "RECORDED_ACCEPTANCE" for s in states.values()), "independent evidence incomplete")

if __name__ == "__main__":
    main()
