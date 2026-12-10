"""SKILL-R2A/R3A: read-only candidate taxonomy and structural coverage.

Topic mappings are NOT independently approved micro-skill equivalences.
Preserve raw bank/skill and question identities; do not use candidate IDs for
runtime mastery or exam coverage claims until semantic review is complete.
Run: python3 scripts/build_skill_taxonomy.py --output /tmp/skill-taxonomy.json
"""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from audit_skill_coverage import ROOT, SOURCE, audit

MATH_TOPICS = {
    "ALG": ("linear_equations", "linear_equations_two_variables",
            "linear_functions", "systems_of_equations", "linear_inequalities"),
    "ADV": ("equivalent_expressions", "quadratics", "polynomial_functions",
            "exponential_functions", "rational_expressions_equations",
            "radicals_and_radical_equations", "absolute_value",
            "nonlinear_functions", "nonlinear_equations_systems"),
    "PSD": ("ratios_rates_units", "percentages", "one_variable_statistics",
            "two_variable_data_scatterplots", "probability_conditional_probability",
            "sampling_margin_of_error", "observational_studies_experiments"),
    "GEO": ("lines_angles_triangles", "area_volume",
            "right_triangles_trigonometry", "circles"),
}
DRILL_DOMAINS = {"da": "ALG", "dv": "ADV", "dp": "PSD", "dg": "GEO"}
RW_TOPICS = {
    "central_ideas": ("central", "central_ideas"),
    "textual_evidence": ("textual_evidence", "command_of_evidence_textual"),
    "quantitative_evidence": ("quantitative_evidence", "command_of_evidence_quantitative"),
    "inferences": ("inference", "inferences"),
    "words_in_context": ("words", "words_in_context"),
    "text_structure_purpose": ("purpose", "structure", "text_structure_purpose"),
    "cross_text_connections": ("cross_text", "cross_text_connections"),
    "transitions": ("transition", "transitions"),
    "rhetorical_synthesis": ("synthesis", "rhetorical_synthesis"),
    "boundaries": ("boundaries",),
    "form_structure_sense": ("form", "form_structure_sense"),
}
RW_ALIAS = {alias: topic for topic, aliases in RW_TOPICS.items() for alias in aliases}
# Author-reviewed topic candidates; not approved micro-skill equivalences.
FOUNDATION_TOPICS = set(["fractions","decimals","integers","order_operations","divisibility","ratios","rates","percent","equations","expressions","geometry","coordinates","patterns","statistics","probability","roots"])
SAT_MATH_TOPICS = {
    "linear": "math.alg.linear_equations",
    "identity": "math.alg.linear_equations",
    "slope": "math.alg.linear_functions",
    "intercept": "math.alg.linear_functions",
    "parallel": "math.alg.linear_functions",
    "perpendicular": "math.alg.linear_functions",
    "function_a": "math.alg.linear_functions",
    "function_b": "math.alg.linear_functions",
    "systems_x": "math.alg.systems_of_equations",
    "systems_y": "math.alg.systems_of_equations",
    "systems_parameter": "math.alg.systems_of_equations",
    "intersection": "math.alg.systems_of_equations",
    "inequality": "math.alg.linear_inequalities",
    "inequality_max": "math.alg.linear_inequalities",
    "larger_root": "math.adv.quadratics",
    "no_real_roots": "math.adv.quadratics",
    "minimum": "math.adv.quadratics",
    "maximum": "math.adv.quadratics",
    "nonnegative_root": "math.adv.quadratics",
    "parameter_a": "math.adv.quadratics",
    "coefficient": "math.adv.equivalent_expressions",
    "polynomial_a": "math.adv.polynomial_functions",
    "growth": "math.adv.exponential_functions",
    "exponential_t": "math.adv.exponential_functions",
    "exponential_b": "math.adv.exponential_functions",
    "rational": "math.adv.rational_expressions_equations",
    "radical": "math.adv.radicals_and_radical_equations",
    "smaller_root": "math.adv.absolute_value",
    "sum_x": "math.adv.nonlinear_equations_systems",
    "intersections": "math.adv.nonlinear_equations_systems",
    "rate": "math.psd.ratios_rates_units",
    "percent": "math.psd.percentages",
    "mean": "math.psd.one_variable_statistics",
    "range": "math.psd.one_variable_statistics",
    "weighted_mean": "math.psd.one_variable_statistics",
    "residual": "math.psd.two_variable_data_scatterplots",
    "conditional": "math.psd.probability_conditional_probability",
    "sampling": "math.psd.sampling_margin_of_error",
    "margin": "math.psd.sampling_margin_of_error",
    "angle": "math.geo.lines_angles_triangles",
    "similarity": "math.geo.lines_angles_triangles",
    "leg": "math.geo.right_triangles_trigonometry",
    "sin": "math.geo.right_triangles_trigonometry",
    "radians": "math.geo.right_triangles_trigonometry",
    "sector": "math.geo.circles",
    "radius": "math.geo.circles",
    "cylinder": "math.geo.area_volume",
    "volume_ratio": "math.geo.area_volume"
}
# Preserve the raw group; classify ambiguous items explicitly, never by name alone.
SPLIT_CANDIDATES = {
    ("sm", "inequality_count"): {
        "R13-SM-016": "math.alg.linear_inequalities",
        "R13-SM-039": "math.adv.absolute_value",
    },
    ("sm", "simplify"): {
        "R13-SM-029": "math.adv.rational_expressions_equations",
        "R13-SM-030": "math.adv.equivalent_expressions",
    },
}
METRICS = ("extra", "hints", "mnemonic", "recall", "transfer")


def raw_id(bank, skill):
    # Stable, collision-resistant ID for this source group. Not a mastery ID.
    payload = json.dumps([bank, skill], ensure_ascii=False, separators=(",", ":"))
    return "raw." + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def topic_candidate(bank, skill):
    if bank == "fm" and skill in FOUNDATION_TOPICS:
        return "math.foundation." + skill
    if bank == "sm":
        return SAT_MATH_TOPICS.get(skill)
    if bank in ("dm", "pi"):
        match = re.fullmatch(r"(ALG|ADV|PSD|GEO)-(\d{2})", skill)
        if match:
            domain, number = match.group(1), int(match.group(2))
            if 1 <= number <= len(MATH_TOPICS[domain]):
                return "math." + domain.lower() + "." + MATH_TOPICS[domain][number - 1]
    if bank in DRILL_DOMAINS:
        domain = DRILL_DOMAINS[bank]
        if skill in MATH_TOPICS[domain]:
            return "math." + domain.lower() + "." + skill
    if bank == "rw" and skill in RW_ALIAS:
        return "english.sat_rw." + RW_ALIAS[skill]
    return None


def build():
    inventory = audit()
    rows = inventory["rows"]
    banks = re.findall(r'new Bank\("([^"]+)","([^"]+)","([^"]+)",(\d+)\)',
                       SOURCE.read_text(encoding="utf-8"))
    question_index = defaultdict(list)
    source_digests = {}
    seen = set()
    for bank, _, filename, expected in banks:
        path = ROOT / "practice/question_bank" / filename
        data = path.read_bytes()
        source_digests[str(path.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
        questions = json.loads(data)["questions"]
        if len(questions) != int(expected):
            raise ValueError("Bank count mismatch: " + bank)
        for q in questions:
            qid = q["id"]
            if qid in seen or not qid:
                raise ValueError("Duplicate or empty question ID: " + qid)
            seen.add(qid)
            skill = q.get("skill", "").strip() or "other"
            question_index[(bank, skill)].append(qid)
    for path in (SOURCE, Path(__file__), ROOT / "scripts/audit_skill_coverage.py",
                 ROOT / "mvc/src/main/java/kz/knowledgeacademy/learning/KnowledgeGalaxy.java"):
        source_digests[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()

    groups = []
    parents = defaultdict(list)
    gaps = []
    for row in rows:
        bank, skill, count = row["bank"], row["skill"], row["items"]
        ids = sorted(question_index.pop((bank, skill)))
        if len(ids) != count:
            raise ValueError("Source group count mismatch")
        gid = raw_id(bank, skill)
        parent = topic_candidate(bank, skill)
        split = SPLIT_CANDIDATES.get((bank, skill), {})
        if split and set(split) != set(ids):
            raise ValueError("Split mapping must cover exact source IDs: " + gid)
        entry = {
            "rawGroupId": gid, "bank": bank, "rawSkill": skill,
            "candidateTopicId": parent, "semanticStatus": "PENDING_REVIEW",
            "questionTopicCandidates": split,
            "splitRequired": bool(split),
            "questionIds": ids,
            "items": count,
            "coverage": {metric: {"present": row.get(metric, 0),
                                  "missing": count - row.get(metric, 0)}
                         for metric in METRICS},
        }
        if skill == "other":
            entry["sourceSkillMissingOrOther"] = True
        groups.append(entry)
        if parent:
            parents[parent].append(gid)
        missing = {k: v["missing"] for k, v in entry["coverage"].items() if v["missing"]}
        # A small raw group is a review signal, not a proven under-covered skill.
        if count <= 2 or missing or not parent:
            gaps.append({"rawGroupId": gid, "candidateTopicId": parent,
                         "items": count, "structuralMissing": missing,
                         "smallGroupReview": count <= 2,
                         "topicMappingPending": parent is None})
    if question_index or len({g["rawGroupId"] for g in groups}) != len(groups):
        raise ValueError("Unmapped source group or group ID collision")
    if sum(g["items"] for g in groups) != len(seen):
        raise ValueError("Question conservation failed")
    for metric in METRICS:
        if sum(g["coverage"][metric]["present"] for g in groups) != inventory["totals"].get(metric, 0):
            raise ValueError("Coverage reconciliation failed: " + metric)
    counts = Counter(g["bank"] for g in groups)
    return {
        "schemaVersion": "skill-taxonomy-candidate-v1",
        "status": "STRUCTURAL_ONLY_SEMANTIC_REVIEW_REQUIRED",
        "sourceSha256": dict(sorted(source_digests.items())),
        "summary": {"banks": len(banks), "questions": len(seen),
                    "rawGroups": len(groups), "rawGroupsByBank": dict(sorted(counts.items())),
                    "candidateTopics": len(parents),
                    "topicMappedRawGroups": sum(len(v) for v in parents.values()),
                    "topicUnmappedRawGroups": sum(g["candidateTopicId"] is None for g in groups),
                    "explicitSplitGroups": sum(g["splitRequired"] for g in groups),
                    "explicitSplitQuestions": sum(len(g["questionTopicCandidates"]) for g in groups),
                    "semanticAcceptedGroups": 0,
                    "smallRawGroups": sum(g["items"] <= 2 for g in groups),
                    "galaxyNodes": inventory["galaxy_nodes"],
                    "structuralTotals": inventory["totals"]},
        "candidateTopics": [{"topicId": topic, "rawGroupIds": sorted(members)}
                            for topic, members in sorted(parents.items())],
        "rawGroups": groups,
        "reviewQueue": sorted(gaps, key=lambda g: (g["items"], g["rawGroupId"])),
    }


def self_test():
    assert topic_candidate("pi", "ALG-01") == topic_candidate("da", "linear_equations")
    assert topic_candidate("dm", "ADV-02") == topic_candidate("dv", "quadratics")
    assert topic_candidate("rw", "transition") == topic_candidate("rw", "transitions")
    assert topic_candidate("rw", "purpose") == topic_candidate("rw", "structure")
    assert topic_candidate("rw", "boundaries") != topic_candidate("rw", "form")
    assert topic_candidate("sm", "maximum") == "math.adv.quadratics"
    assert topic_candidate("sm", "inequality_count") is None
    assert topic_candidate("sm", "simplify") is None
    assert topic_candidate("fm", "fractions") == "math.foundation.fractions"
    assert len(SAT_MATH_TOPICS) == 48
    assert len(FOUNDATION_TOPICS) == 16
    assert len(set(SPLIT_CANDIDATES[("sm", "inequality_count")].values())) == 2
    assert topic_candidate("pi", "EN-A1-01") is None
    assert topic_candidate("dm", "ADV-99") is None
    assert raw_id("mm", "Slope") != raw_id("tm", "Slope")
    assert raw_id("mm", "Slope") == raw_id("mm", "Slope")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    result = build()
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
