import csv
import json
from pathlib import Path

base_path = next(Path("eval/scorecards").glob("best-p6__*per_question.csv"))
with base_path.open(encoding="utf-8") as f:
    base = {r["question_id"]: r for r in csv.DictReader(f)}

run = max(Path("eval/runs").glob("eval-*.jsonl"), key=lambda p: p.stat().st_mtime)
for line in run.read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    if "verdict" not in r:
        continue
    b = base[r["id"]]
    verdict_changed = r["verdict"] != b["verdict"]
    cite_changed = r["cite_hit"] != (float(b["cite_hit"]) == 1.0)
    if verdict_changed or cite_changed:
        print(f"\n{r['id']} | verdict {b['verdict']} -> {r['verdict']} | "
              f"cite_hit {b['cite_hit']} -> {r['cite_hit']} | coverage {r['coverage']}")
        print(r["answer"])