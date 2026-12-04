import csv
import json
import sys
from pathlib import Path

from app import rag
from app.config import settings

retrieval_only = "--retrieval-only" in sys.argv
lines = Path("eval/test_set.jsonl").read_text(encoding="utf-8").splitlines()
tests = [json.loads(l) for l in lines if l.strip()]
csv_path = next(Path("eval/scorecards").glob("best-p6__*per_question.csv"))
with csv_path.open(encoding="utf-8") as f:
    base = {r["question_id"]: r for r in csv.DictReader(f)}

COVERAGE = {"answered": "full", "answered_with_caveat": "partial", "refused": "none"}
diffs = []
for q in tests:
    b = base[q["id"]]
    if retrieval_only:
        top1 = float(rag.retrieve(q["question"])[0]["similarity"])
        gated = top1 < settings.gate_threshold
    else:
        r = rag.ask(q["question"])
        top1, gated = r["top1"], r["gated"]

    problems = []
    if abs(top1 - float(b["top1"])) > 0.002:
        problems.append(f"top1 {b['top1']} -> {top1:.4f}")
    if str(gated) != b["gated"]:
        problems.append(f"gated {b['gated']} -> {gated}")
    if not retrieval_only:
        expected = "none" if b["gated"] == "True" else COVERAGE.get(b["final_outcome"], COVERAGE.get(b["llm_outcome"]))
        if r["coverage"] != expected:
            problems.append(f"coverage {expected} -> {r['coverage']}")
        if b["cite_hit"]:
            cited = {c["page"] for c in r["citations"]}
            exp = set(q["expected_pages"])
            hit = bool(cited & exp) if q["pages_needed"] == "any" else exp <= cited
            if hit != (float(b["cite_hit"]) == 1.0):
                problems.append(f"cite_hit {b['cite_hit']} -> {float(hit)}")
    if problems:
        diffs.append(q["id"])
        print(q["id"], "|", "; ".join(problems))
    else:
        print(q["id"], "ok")

print(f"\nMatching: {len(tests) - len(diffs)}/{len(tests)} | different: {diffs}")