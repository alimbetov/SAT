#!/usr/bin/env python3
"""Validate connected candidate banks; not a semantic or pedagogical qualification."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "practice/question_bank"
LANGS = ("kk", "ru", "en")

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def nonempty(x):
    return isinstance(x, str) and bool(x.strip())

def localized(x):
    return isinstance(x, dict) and all(nonempty(x.get(l)) for l in LANGS)

def main():
    html = (ROOT / "simulator/index.html").read_text(encoding="utf-8")
    docker = (ROOT / "simulator/Dockerfile").read_text(encoding="utf-8")
    source = re.search(r"const sources=({[\s\S]*?});", html)
    require(source is not None, "missing simulator sources")
    entries = re.findall(r'(\w+):\["([^"]+)","([^"]+\.json)",\s*(\d+)\]', source.group(1))
    require(len(entries) == 14, "unexpected source count")
    require(len({e[0] for e in entries}) == len(entries), "duplicate source id")
    require(len({e[2] for e in entries}) == len(entries), "duplicate source file")
    ids = set()
    metrics = Counter()
    for bank_id, label, filename, count in entries:
        require("practice/question_bank/" + filename in docker, f"{filename}: absent from Docker")
        bank = json.loads((BANK / filename).read_text(encoding="utf-8"))
        qs = bank["questions"]
        require(len(qs) == int(count), f"{filename}: source count mismatch")
        require(bank["status"] == "candidate", f"{filename}: unexpected status")
        for q in qs:
            tag = q["id"]
            require(nonempty(tag) and tag not in ids, f"{tag}: duplicate or invalid ID")
            ids.add(tag)
            require(nonempty(q.get("stem_en")) or nonempty(q.get("passage_en")) or nonempty(q.get("stem", {}).get("en")), f"{tag}: absent stem")
            explanation = q.get("explanation", {})
            require(any(nonempty(explanation.get(l)) for l in LANGS), f"{tag}: absent explanation")
            for l in LANGS:
                metrics[l] += int(nonempty(explanation.get(l)))
            metrics["trilingual"] += int(localized(explanation))
            require(nonempty(str(q.get("answer", q.get("answer_en", "")))), f"{tag}: missing answer")
            opts = q.get("options_en")
            if opts is not None:
                require(2 <= len(opts) <= 4 and all(nonempty(x) for x in opts) and len(set(opts)) == len(opts), f"{tag}: invalid options")
                key = q.get("key")
                require(key in list("ABCD"[:len(opts)]), f"{tag}: invalid key")
                require(opts["ABCD".index(key)] == q.get("answer_en"), f"{tag}: answer/key mismatch")
                if "options_localized" in q:
                    ol = q["options_localized"]
                    require(len(ol) == len(opts) and all(localized(x) for x in ol), f"{tag}: localized option count/fields")
                    require([x["en"] for x in ol] == opts, f"{tag}: English option mapping")
            p = q.get("pedagogy")
            if p is not None:
                require(p["version"] == "extra/1", f"{tag}: EXTRA version")
                require(all(localized(p.get(f)) for f in ("concept", "hint", "check", "trap", "alternative")), f"{tag}: EXTRA explanation fields")
                require(len(p.get("steps", [])) >= 3 and all(localized(s) for s in p["steps"]), f"{tag}: EXTRA steps")
                transfer = p.get("transfer", {})
                require(localized(transfer.get("prompt")) and localized(transfer.get("solution")) and nonempty(str(transfer.get("answer", ""))), f"{tag}: EXTRA transfer")
                if opts is not None:
                    reasons = p.get("option_rationales", {})
                    require(set(reasons) == set(opts) and all(localized(x) for x in reasons.values()), f"{tag}: EXTRA option rationales")
                trace = p.get("trace")
                if trace is not None:
                    require(localized(trace.get("title")), f"{tag}: trace title")
                    cols = trace.get("columns", [])
                    rows = trace.get("rows", [])
                    require(len(cols) >= 2 and all(localized(c) for c in cols), f"{tag}: trace columns")
                    require(len(rows) >= 2 and all(len(row) == len(cols) and all(nonempty(c) for c in row) for row in rows), f"{tag}: trace rows")
                    metrics["trace"] += 1
                graph = p.get("graph")
                if graph is not None:
                    require(localized(graph.get("title")), f"{tag}: graph title")
                    bounds = [graph[k] for k in ("xMin", "xMax", "yMin", "yMax", "initialX")]
                    require(all(isinstance(v, (int, float)) and -100 <= v <= 100 for v in bounds), f"{tag}: graph bounds")
                    require(0 < graph["xMax"] - graph["xMin"] <= 100 and 0 < graph["yMax"] - graph["yMin"] <= 100, f"{tag}: graph range")
                    require(graph["xMin"] <= graph["initialX"] <= graph["xMax"], f"{tag}: graph cursor")
                    curves = graph["curves"]
                    require(1 <= len(curves) <= 3 and all(nonempty(c["label"]) and len(c["coefficients"]) == 3 and all(isinstance(v, (int, float)) and -100 <= v <= 100 for v in c["coefficients"]) for c in curves), f"{tag}: graph curves")
                    metrics["graph"] += 1
                triangle = p.get("triangle")
                if triangle is not None:
                    require(localized(triangle.get("title")), f"{tag}: triangle title")
                    require(0 < triangle["opposite"] < triangle["hypotenuse"] <= 100, f"{tag}: triangle sides")
                    metrics["triangle"] += 1
                metrics["extra"] += 1
        if bank_id == "cs":
            grades = Counter(q.get("grade") for q in qs)
            require(grades[6] == grades[9] and sum(grades.values()) == len(qs), "CS grade balance")
            require(all(localized(q["explanation"]) and localized(q["stem"]) for q in qs), "CS localization")
        if bank_id in ("dm", "da"):
            require(all(localized(q["explanation"]) and localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in qs), "math diagnostic/algebra localization regression")
        if bank_id == "fm":
            require(all(q.get("pedagogy") is not None for q in qs), "Foundation EXTRA regression")
        if bank_id == "dv":
            translated = [q for q in qs if localized(q["explanation"])]
            require(len(translated) >= 80, "Advanced Math localization regression")
            require(all(localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in translated), "Advanced Math localized stem/options")
        if bank_id == "de":
            require(all(localized(q["explanation"]) for q in qs), "English diagnostic localization regression")
        if bank_id == "pi":
            require(all(localized(q["explanation"]) for q in qs), "pilot localization regression")
        print(f"{bank_id}: {len(qs)} candidate items")
    require(len(ids) >= 1107, "inventory regression")
    require(metrics["trilingual"] >= 663, "trilingual coverage regression")
    require(metrics["extra"] >= 87, "EXTRA coverage regression")
    require(metrics["trace"] >= 7, "trace coverage regression")
    require(metrics["graph"] >= 4, "graph coverage regression")
    require(metrics["triangle"] >= 1, "triangle coverage regression")
    print(f"PASS: {len(ids)} unique IDs; language fields and EXTRA: {dict(metrics)}")
    print("NOT COVERED: independent correctness, translation quality, semantic duplicates, mastery or official SAT score.")

if __name__ == "__main__":
    main()
