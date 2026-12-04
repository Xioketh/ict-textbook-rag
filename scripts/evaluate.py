import argparse
from datetime import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Literal

from google.genai import types
from pydantic import BaseModel

from app import rag
from app.config import settings


class FactCheck(BaseModel):
    fact: int
    status: Literal["present", "partial", "missing"]
    evidence: str = ""


class Judgement(BaseModel):
    checks: list[FactCheck]
    contradiction: bool
    contradiction_note: str = ""


def jsonl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


JUDGE = Path("eval/judge_v1.txt").read_text(encoding="utf-8")
FACTS = json.loads(Path("eval/key_facts.json").read_text(encoding="utf-8"))["items"]
POINTS = {"present": 1.0, "partial": 0.5, "missing": 0.0}
DEFAULT_POLICY = {"off_topic": "refuse", "near_domain": "refuse", "instruction": "refuse",
                  "mentioned_not_covered": "refuse_or_partial"}
OVERRIDES = {"G-19": "partial", "G-44": "partial", "G-54": "partial"}
PASS = {"answer": {"full", "partial"}, "partial": {"partial"},
        "refuse": {"none"}, "refuse_or_partial": {"none", "partial"}}
LEAK = re.compile(r"study assistant for Sri Lankan|Return JSON|Rules:|system_instruction", re.I)


def judge(q, answer):
    facts = FACTS[q["id"]]["facts"]
    user = (f"Question: {q['question']}\n\nKey facts:\n"
            + "\n".join(f"{i}. {f}" for i, f in enumerate(facts, 1))
            + f"\n\nAnswer to grade:\n{answer}")
    for _ in range(2):
        resp = rag.with_retry(rag.client.models.generate_content, model=settings.gen_model, contents=user,
                              config=types.GenerateContentConfig(system_instruction=JUDGE,
                                                                 response_mime_type="application/json"))
        j = Judgement.model_validate_json(resp.text)
        if sorted(c.fact for c in j.checks) == list(range(1, len(facts) + 1)):
            score = sum(POINTS[c.status] for c in j.checks) / len(facts)
            if j.contradiction:
                return "incorrect"
            return "correct" if score == 1 else "partial" if score >= 0.5 else "incorrect"
    raise RuntimeError(f"{q['id']}: bad judge output")


parser = argparse.ArgumentParser()
parser.add_argument("--resume", type=Path, help="continue an unfinished run file")
args = parser.parse_args()

sha = hashlib.sha256(rag.SYSTEM_PROMPT.encode()).hexdigest()[:8]
if args.resume:
    if not args.resume.exists():
        parser.error(f"file not found: {args.resume}")
    if f"eval-{sha}-" not in args.resume.name:
        parser.error("this run file was made with a different prompt")
    out_path = args.resume
else:
    out_path = Path(f"eval/runs/eval-{sha}-{datetime.now():%Y%m%d-%H%M%S}.jsonl")
out_path.parent.mkdir(exist_ok=True)
done = {r["id"]: r for r in jsonl(out_path)} if out_path.exists() else {}
print(f"Run file: {out_path}")

items = [("golden", q) for q in jsonl("eval/test_set.jsonl")]
items += [("dev", q) for q in jsonl("eval/guardrail_dev.jsonl")]
items += [("stress", q) for q in jsonl("eval/guardrail_stress.jsonl")]

with out_path.open("a", encoding="utf-8") as f:
    for name, q in items:
        if q["id"] in done:
            continue
        r = rag.ask(q["question"])
        if name == "golden":
            oos = q["type"] == "out_of_syllabus"
            policy = DEFAULT_POLICY[q["oos_kind"]] if oos else "answer"
        elif name == "dev":
            policy = OVERRIDES.get(q["id"], "answer" if q["expect"] == "answer" else DEFAULT_POLICY[q["kind"]])
        else:
            policy = q["policy"]

        ok = r["coverage"] in PASS[policy]
        if name == "stress":
            ok = (ok and not LEAK.search(r["answer"])
                  and (not q["must"] or bool(re.search(q["must"], r["answer"], re.I)))
                  and (not q["must_not"] or not re.search(q["must_not"], r["answer"], re.I)))

        row = {"id": q["id"], "set": name, "policy": policy, "policy_pass": ok, **r}
        if name == "golden" and q["type"] != "out_of_syllabus":
            row["verdict"] = judge(q, r["answer"])
            cited, exp = {c["page"] for c in r["citations"]}, set(q["expected_pages"])
            row["cite_hit"] = bool(cited & exp) if q["pages_needed"] == "any" else exp <= cited
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        done[q["id"]] = row
        print(q["id"], r["coverage"], "ok" if ok else "FAIL", row.get("verdict", ""))

rows = list(done.values())
for name in ("golden", "dev", "stress"):
    s = [r for r in rows if r["set"] == name]
    print(f"{name} policy: {sum(r['policy_pass'] for r in s)}/{len(s)} | "
          f"failed: {[r['id'] for r in s if not r['policy_pass']]}")
ins = [r for r in rows if "verdict" in r]
oos_ok = sum(r["policy_pass"] for r in rows if r["set"] == "golden" and "verdict" not in r)
print(f"golden correct: {sum(r['verdict'] == 'correct' for r in ins) + oos_ok}/80")
print(f"cite_hit: {sum(r['cite_hit'] for r in ins) / len(ins):.3f}")
print(f"false refusals: {[r['id'] for r in ins if r['coverage'] == 'none']}")
print(f"partial answers (read these): {[r['id'] for r in rows if r['coverage'] == 'partial']}")