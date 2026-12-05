"""Save a finished eval run as a committed scorecard (no Gemini calls)."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from scripts.gate import jsonl, report

LABEL = "p8-v4"
OUT = Path("eval/scorecards")

parser = argparse.ArgumentParser()
parser.add_argument("run_file", type=Path)
run = parser.parse_args().run_file
rows = jsonl(run)
if report(rows) != 0:
    raise SystemExit("Not saved: this run does not pass the gate.")

ins = [r for r in rows if "verdict" in r]
golden = [r for r in rows if r["set"] == "golden"]
oos = [r for r in golden if "verdict" not in r]
sets = {n: [r for r in rows if r["set"] == n] for n in ("dev", "stress")}
card = {
    "label": LABEL,
    "run_id": run.stem,
    "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "test_set_sha": hashlib.sha256(Path("eval/test_set.jsonl").read_bytes()).hexdigest()[:12],
    "prompt_version": "v4",
    "e2e_strict": (sum(r["verdict"] == "correct" for r in ins) + sum(r["policy_pass"] for r in oos)) / len(golden),
    "cite_hit": sum(r["cite_hit"] for r in ins) / len(ins),
    "oos_refusal": sum(r["policy_pass"] for r in oos) / len(oos),
    "false_refusal": sum(r["coverage"] == "none" for r in ins) / len(ins),
    **{f"guard_{n}_pass": f"{sum(r['policy_pass'] for r in s)}/{len(s)}" for n, s in sets.items()},
}

OUT.joinpath(f"{LABEL}__{run.stem}.json").write_text(json.dumps(card, indent=2), encoding="utf-8")

fields = ["question_id", "set", "policy", "policy_pass", "coverage", "verdict", "cite_hit", "top1", "gated"]
with OUT.joinpath(f"{LABEL}__{run.stem}__per_question.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields, extrasaction="ignore")
    w.writeheader()
    w.writerows({"question_id": r["id"], **r} for r in rows)

index = OUT / "index.csv"
with index.open(newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    cols = reader.fieldnames
    old = [r for r in reader if r["run_id"] != card["run_id"]]
with index.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(old + [card])
print(f"\nSaved scorecard {LABEL} (test set {card['test_set_sha']})")