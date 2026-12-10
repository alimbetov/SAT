"""Review admission contract. No inferred approvals, no runtime publication.

A separate reviewer must provide a decision document; this validator checks
completeness and source binding, not the reviewer's identity or competence.
"""
import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

CHECKS = {"keyCorrect", "localizedMeaningEquivalent", "objectiveMatchesTask",
          "microSkillEquivalence", "difficultyConsistent", "pedagogicalQuality"}

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def nonblank(value):
    return isinstance(value, str) and bool(value.strip())

def registry(taxonomy, decisions):
    manifest = taxonomy["independentReviewManifest"]
    require(manifest["schemaVersion"] == "micro-skill-review-input-v1", "unsupported manifest")
    inputs = {q["questionId"]: q for q in manifest["items"]}
    require(len(inputs) == len(manifest["items"]), "duplicate review inputs")
    candidates = defaultdict(set)
    for qid, item in inputs.items():
        bound = {k: item[k] for k in ("bank", "sourceFile", "questionSha256", "questionId",
                 "rawGroupId", "candidateTopicId", "candidateMicroSkillId", "objective", "workedKeyCheck")}
        require(digest(bound) == item["reviewInputSha256"], "corrupt review input: " + qid)
        candidates[item["candidateMicroSkillId"]].add(qid)
    require(decisions.get("schemaVersion") == "micro-skill-review-decisions-v1", "unsupported decisions")
    approved = {}
    seen = set()
    for decision in decisions.get("items", []):
        qid = decision["questionId"]
        require(qid in inputs and qid not in seen, "unknown or repeated decision: " + qid)
        seen.add(qid)
        require(decision.get("reviewInputSha256") == inputs[qid]["reviewInputSha256"], "stale review: " + qid)
        require(nonblank(decision.get("reviewer")) and nonblank(decision.get("reviewedAt"))
                and nonblank(decision.get("reviewRationale")), "missing reviewer evidence: " + qid)
        require(decision.get("decision") in ("APPROVE", "REJECT"), "invalid decision: " + qid)
        if decision["decision"] == "APPROVE":
            checks = decision.get("checks", {})
            require(set(checks) == CHECKS and all(checks[k] is True for k in CHECKS),
                    "incomplete affirmative checks: " + qid)
            approved[qid] = decision
    admitted = {}
    used_candidates = set()
    used_canonical = set()
    for group in decisions.get("canonicalGroups", []):
        canonical = group["canonicalMicroSkillId"]
        mids = group["candidateMicroSkillIds"]
        require(isinstance(canonical, str) and re.fullmatch(r"[a-z][a-z0-9_.-]*", canonical)
                and canonical not in used_canonical, "invalid or duplicate canonical ID")
        require(isinstance(mids, list) and mids and len(set(mids)) == len(mids)
                and all(m in candidates and m not in used_candidates for m in mids), "invalid candidate group")
        require(group.get("decision") == "APPROVE" and nonblank(group.get("reviewer"))
                and nonblank(group.get("reviewedAt")) and nonblank(group.get("reviewRationale"))
                and group.get("equivalentLearningObjective") is True, "missing group review evidence")
        ids = set().union(*(candidates[m] for m in mids))
        require(ids <= approved.keys(), "canonical group contains unapproved questions")
        expected = {qid: inputs[qid]["reviewInputSha256"] for qid in sorted(ids)}
        require(group.get("reviewInputSha256ByQuestion") == expected, "stale or incomplete group review binding")
        used_candidates.update(mids)
        used_canonical.add(canonical)
        admitted[canonical] = {"candidateMicroSkillIds": sorted(mids), "questionIds": sorted(ids),
                               "reviewer": group["reviewer"], "reviewedAt": group["reviewedAt"],
                               "reviewRationale": group["reviewRationale"],
                               "reviewInputSha256ByQuestion": expected}
    admitted_questions = {qid for group in admitted.values() for qid in group["questionIds"]}
    return {"schemaVersion": "reviewed-micro-skill-registry-v1",
            "status": "REVIEW_RECORDS_VALIDATED_NOT_RUNTIME_PUBLISHED" if admitted else "EMPTY_PENDING_REVIEW",
            "reviewerIdentityVerified": False, "runtimePublicationAuthorized": False,
            "summary": {"sourceQuestions": len(inputs), "sourceCandidates": len(candidates),
                        "approvedQuestionRecords": len(approved),
                        "admittedQuestions": len(admitted_questions), "admittedCandidates": len(used_candidates),
                        "canonicalGroups": len(admitted)},
            "groups": [{"canonicalMicroSkillId": k, **v} for k, v in sorted(admitted.items())]}

def empty_decisions():
    return {"schemaVersion": "micro-skill-review-decisions-v1", "items": [], "canonicalGroups": []}

def self_test():
    bound = {"bank": "b", "sourceFile": "b.json", "questionSha256": "source",
             "questionId": "q", "rawGroupId": "r", "candidateTopicId": "t",
             "candidateMicroSkillId": "t.m", "objective": "m", "workedKeyCheck": "key"}
    sha = digest(bound)
    taxonomy = {"independentReviewManifest": {"schemaVersion": "micro-skill-review-input-v1",
                 "items": [{**bound, "reviewInputSha256": sha}]}}
    decisions = empty_decisions()
    assert registry(taxonomy, decisions)["summary"]["admittedQuestions"] == 0
    decisions["items"] = [{"questionId": "q", "reviewInputSha256": sha, "decision": "APPROVE",
                          "reviewer": "synthetic-test", "reviewedAt": "synthetic-test",
                          "reviewRationale": "synthetic-test", "checks": {k: True for k in CHECKS}}]
    assert registry(taxonomy, decisions)["summary"]["admittedQuestions"] == 0
    group = {"canonicalMicroSkillId": "t.m", "candidateMicroSkillIds": ["t.m"], "decision": "APPROVE",
             "reviewer": "synthetic-test", "reviewedAt": "synthetic-test", "reviewRationale": "synthetic-test",
             "equivalentLearningObjective": True, "reviewInputSha256ByQuestion": {"q": sha}}
    decisions["canonicalGroups"] = [group]
    assert registry(taxonomy, decisions)["summary"]["admittedQuestions"] == 1
    for mutation in ("stale", "missing-check", "duplicate", "group-binding"):
        altered = json.loads(json.dumps(decisions))
        if mutation == "stale":
            altered["items"][0]["reviewInputSha256"] = "stale"
        elif mutation == "missing-check":
            altered["items"][0]["checks"]["keyCorrect"] = False
        elif mutation == "duplicate":
            altered["canonicalGroups"].append(group)
        else:
            altered["canonicalGroups"][0]["reviewInputSha256ByQuestion"] = {}
        try:
            registry(taxonomy, altered)
        except ValueError:
            pass
        else:
            raise AssertionError("fail-closed regression: " + mutation)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--taxonomy", type=Path, required=True)
    parser.add_argument("--decisions", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    taxonomy = json.loads(args.taxonomy.read_text(encoding="utf-8"))
    decisions = json.loads(args.decisions.read_text(encoding="utf-8")) if args.decisions else empty_decisions()
    result = registry(taxonomy, decisions)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))

if __name__ == "__main__":
    main()
