"""Read-only inventory; raw bank+skill is not a normalized pedagogical concept."""
import argparse
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "mvc/src/main/java/kz/knowledgeacademy/bank/QuestionBank.java"
GALAXY = ROOT / "mvc/src/main/java/kz/knowledgeacademy/learning/KnowledgeGalaxy.java"

def localized(value):
    return isinstance(value, dict) and all(isinstance(value.get(l), str) and value[l].strip() for l in ("ru","kk","en"))

def audit():
    banks = re.findall(r'new Bank\("([^"]+)","([^"]+)","([^"]+)",(\d+)\)', SOURCE.read_text(encoding="utf-8"))
    assert len(banks) == 14, "Unexpected canonical registry"
    groups = defaultdict(Counter)
    seen = set()
    for bank, _, filename, count in banks:
        questions = json.loads((ROOT / "practice/question_bank" / filename).read_text(encoding="utf-8"))["questions"]
        assert len(questions) == int(count), bank
        for q in questions:
            assert q["id"] not in seen, q["id"]
            seen.add(q["id"])
            skill = q.get("skill", "").strip() or "other"
            p = q.get("pedagogy") or {}
            h = p.get("progressive_hints") or []
            t = p.get("transfer") or {}
            row = groups[(bank, skill)]
            row.update({"items":1, "extra":int(bool(p)), "hints":int(len(h)==3 and all(localized(x) for x in h)),
                        "mnemonic":int(localized(p.get("mnemonic"))), "recall":int(localized(p.get("recall_prompt"))),
                        "transfer":int(bool(localized(t.get("prompt")) and localized(t.get("solution")) and str(t.get("answer","")).strip()))})
    nodes = re.findall(r'\bn\("([^"]+)","([^"]+)"', GALAXY.read_text(encoding="utf-8"))
    assert len(nodes)==60 and len(set(nodes))==60 and set(nodes)<=set(groups), "Galaxy binding"
    rows = [{"bank":b,"skill":s,**c} for (b,s),c in sorted(groups.items())]
    totals = Counter()
    for c in groups.values():
        totals.update(c)
    bins = Counter("1" if r["items"]==1 else "2" if r["items"]==2 else "3-5" if r["items"]<=5 else "6-9" if r["items"]<=9 else "10+" for r in rows)
    return {"scope":"raw bank+skill; structural inventory only", "banks":len(banks), "groups":len(rows), "totals":dict(totals), "bins":dict(bins),
            "galaxy_nodes":len(nodes), "rows":rows}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit()
    data = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")
