#!/usr/bin/env python3
"""R13 candidate admission checks. Structural/author-reference checks, not independent pedagogy."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import json
import re
import math

ROOT = Path(__file__).resolve().parents[1] / "practice" / "question_bank"
FILES = {
    "r13_1_math_foundation.json": (40, "FM"),
    "r13_2_sat_math.json": (60, "SM"),
    "r13_3_english_foundation.json": (108, "EF"),
    "r13_4_sat_reading_writing.json": (120, "RW"),
}
LANGS = ("kk", "ru", "en")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def norm(value):
    return str(value).replace("−", "-").replace(" ", "")

def numeric(value):
    return F(re.sub(r"(cm[²³]?|°|%)$", "", norm(value)))

# Explicit author reference formulas. Symbolic entries are reference strings,
# not a computer algebra proof. Update only after reviewing changed stems.
FM = [F(3,4)+F(1,8),F(5,6)-F(1,4),F(2,3)*F(9,10),F(3,5)/F(9,10),
      24*F(5,8),F("4.8")+F(".75"),F("2.4")*F(".35"),F("7.2")/F(".6"),
      -7+12-9,-4*(3-8),18-2*(3+4),math.gcd(18,24),math.lcm(6,14),"2:3",
      45*F(2,5),900*F(7,3),30/F("2.5"),240*F(15,100),8000*F(75,100),
      100*F(650-500,500),4800/F(".8"),31-13,F(28+7,5),F(27,3)-4,
      F(20-2,7-4),"2a+8",3*(-2)**2+2,F(34,2)-11,F(12*7,2),180-48-67,
      4**3,8*6-2*3,"II",abs(5-(-2)),19+(19-14),"3,5,7",F(4+7+7+10+12,5),
      F(5+9,2),F(3,10),math.isqrt(81)+2**3]
SM = [F(27+15,10-3),F(54+1,5),F(10,4+6),F("4.2")/F(".3"),-2-5,
      F(-5-7,4+2),F(5+4,9-3),-2-3*4,8-(-2)*(-3),F(-2,5),F(1,4),
      F(13+2,3),F(8-F(16-8,2),2),F(3*4,2),"x<-4",5-1,(140-45)//12,
      2*F(12+3,3)-3,F(-7-5,4),9-2*F(24-9,7-2),F(-12,4),max(3,4),"k>9",
      -8,-16+F(10**2,4),max(5,-1),4-6,F(6-2**3+2*2**2,2),
      "x+4","x^5y^3",15,3*3,math.isqrt(54//6),1+3*2,2+2*3,F(7**2-1,2),
      3,min(F(5+9,2),F(5-9,2)),7,4-1,1,7,F("3.6")/F(12,60),
      100*F(100-96,100),5*18-67,(15-7)-(10-2),25-(F("1.8")*10+4),
      F(9,60)/F(24,60),F(70,200)*1200,48+3,F(12*15+8*25,20),F(180*4,9),
      "4:9",math.isqrt(17**2-8**2),F(5,13),"12π",math.isqrt(49),"90π",
      F(3,2)**3,"5π/6"]

def localized(mapping):
    return isinstance(mapping, dict) and all(isinstance(mapping.get(l), str)
        and mapping[l].strip() for l in LANGS)

def main():
    ids = set()
    banks = {}
    for name, (count, prefix) in FILES.items():
        data = json.loads((ROOT / name).read_text(encoding="utf-8"))
        questions = data["questions"]
        require(len(questions) == count, f"{name}: count")
        require(data["status"] == "candidate", f"{name}: unexpected admission state")
        banks[prefix] = questions
        seen_text = set()
        for i, q in enumerate(questions, 1):
            tag = q["id"]
            require(tag == f"R13-{prefix}-{i:03}", f"{tag}: invalid sequence")
            require(tag not in ids, f"{tag}: duplicate ID")
            ids.add(tag)
            require(localized(q.get("explanation")), f"{tag}: missing explanation locale")
            if prefix in ("FM", "SM"):
                require(localized(q.get("stem")), f"{tag}: missing stem locale")
                require(bool(q.get("answer") and q.get("worked_steps")), f"{tag}: missing math answer")
                if prefix == "SM":
                    require(bool(q.get("given")), f"{tag}: missing shared given")
                identity = (norm(q["stem"]["en"]), norm(q.get("given", "")))
            else:
                opts = q["options_en"]
                require(len(opts) == 4 and len(set(opts)) == 4 and all(x.strip() for x in opts), f"{tag}: options")
                require(q["key"] in ("A","B","C","D"), f"{tag}: invalid key")
                require(opts["ABCD".index(q["key"])] == q["answer_en"], f"{tag}: key mismatch")
                if prefix == "EF":
                    require(localized(q.get("instruction")), f"{tag}: missing instruction locale")
                    require(q["transfer"]["stem_en"] and q["transfer"]["answer_en"], f"{tag}: missing transfer")
                    identity = norm(q["stem_en"])
                else:
                    require(q["passage_en"].strip() and q["prompt_en"].strip(), f"{tag}: missing text")
                    identity = (norm(q["passage_en"]), norm(q["prompt_en"]))
            require(identity not in seen_text, f"{tag}: exact duplicate within package")
            seen_text.add(identity)
    extra_count = 0
    extra_option_count = 0
    for prefix, questions in banks.items():
        for q in questions:
            p = q.get("pedagogy")
            if prefix == "EF" and int(q["id"].split("-")[-1]) > 40:
                require(p is not None and len(p.get("progressive_hints", [])) == 3 and all(localized(h) for h in p["progressive_hints"]), f"{q['id']}: new foundation guided coverage")
            if not p:
                continue
            tag = q["id"]
            if "mnemonic" in p or "recall_prompt" in p:
                require(localized(p.get("mnemonic")) and localized(p.get("recall_prompt")), f"{tag}: incomplete memory scaffold")
            if prefix == "EF" and (int(tag.split("-")[-1]) in (1,7,11,23,35,73,74,75,76) or int(tag.split("-")[-1]) >= 77):
                require(localized(p.get("mnemonic")) and localized(p.get("recall_prompt")), f"{tag}: memory pilot regression")
            if prefix == "RW" and (int(tag.split("-")[-1]) <= 4 or int(tag.split("-")[-1]) >= 61):
                require(localized(p.get("mnemonic")) and localized(p.get("recall_prompt")), f"{tag}: RW memory regression")
                require(len(p.get("progressive_hints", [])) == 3 and all(localized(h) for h in p["progressive_hints"]), f"{tag}: RW hint regression")
            require(p.get("version") == "extra/1", f"{tag}: EXTRA version")
            for field in ("concept", "hint", "check", "trap", "alternative"):
                require(localized(p.get(field)), f"{tag}: missing EXTRA {field}")
            require(len(p.get("steps", [])) >= 3 and all(localized(x) for x in p["steps"]), f"{tag}: EXTRA steps")
            transfer = p.get("transfer", {})
            require(localized(transfer.get("prompt")) and localized(transfer.get("solution")) and bool(transfer.get("answer")), f"{tag}: EXTRA transfer")
            if "options_en" in q:
                reasons = p.get("option_rationales", {})
                require(set(reasons) == set(q["options_en"]) and all(localized(x) for x in reasons.values()), f"{tag}: EXTRA option rationales")
                extra_option_count += len(reasons)
            extra_count += 1
    require(extra_count >= 8, "EXTRA pilot regression")
    print(f"EXTRA structured lessons: {extra_count}/328; localized option rationales: {extra_option_count}")
    require(len(ids) == 328, "total unique IDs")
    for prefix, refs in (("FM", FM), ("SM", SM)):
        require(len(refs) == len(banks[prefix]), f"{prefix}: reference count")
        for q, expected in zip(banks[prefix], refs):
            actual = q["answer"]
            ok = norm(actual) == norm(expected) if isinstance(expected, str) else numeric(actual) == expected
            require(ok, f"{q['id']}: answer mismatch {actual!r} != {expected!r}")
    require(Counter(q["level"] for q in banks["EF"]) == dict.fromkeys(("A1","A2","B1","B2"), 27), "CEFR counts")
    domains = {"Information and Ideas":31,"Craft and Structure":32,"Expression of Ideas":27,"Standard English Conventions":30}
    require(Counter(q["domain"] for q in banks["RW"]) == domains, "RW domains")
    require(Counter(q["domain"] for q in banks["SM"]) == {"Algebra":21,"Advanced Math":21,"Problem-Solving and Data Analysis":9,"Geometry and Trigonometry":9}, "SM domains")
    keys = "".join(q["key"] for q in banks["RW"])
    require(Counter(keys) == dict.fromkeys("ABCD", 30), "RW key balance")
    require(not re.search(r"(.)\1\1", keys), "RW run of three")
    require(not any(keys[i:i+4] == keys[i+4:i+8] for i in range(len(keys)-7)), "RW adjacent repeated four-key block")
    print("PASS: 328 IDs, 328 localized explanations, 100 math reference checks, 228 MCQ key checks, domain counts and exact in-package duplicate checks.")
    print("NOT COVERED: independent semantic/linguistic review, cross-bank similarity, full transfer coverage, difficulty calibration, canonical admission.")

if __name__ == "__main__":
    main()
