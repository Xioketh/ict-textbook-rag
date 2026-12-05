"""CI eval gate: check a finished eval run against the approved thresholds."""
import argparse
import json
import sys
from pathlib import Path

MIN_GOLDEN_CORRECT = 81
MIN_CITE_HIT = 0.93
EVAL_FILES = {"golden": "eval/test_set.jsonl",
              "dev": "eval/guardrail_dev.jsonl",
              "stress": "eval/guardrail_stress.jsonl"}


def jsonl(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    return [json.loads(l) for l in text.splitlines() if l.strip()]


def report(rows) -> int:
    """Print the summary. Return 0 if the gate passes, 1 if it fails."""
    failures = []
    have = {r["id"] for r in rows}
    for name, path in EVAL_FILES.items():
        s = [r for r in rows if r["set"] == name]
        failed = [r["id"] for r in s if not r["policy_pass"]]
        missing = [q["id"] for q in jsonl(path) if q["id"] not in have]
        print(f"{name} policy: {len(s) - len(failed)}/{len(s)} | failed: {failed}")
        if failed:
            failures.append(f"{name} policy failures: {failed}")
        if missing:
            failures.append(f"{name} run is incomplete: {len(missing)} questions missing")

    ins = [r for r in rows if "verdict" in r]
    oos_ok = sum(r["policy_pass"] for r in rows if r["set"] == "golden" and "verdict" not in r)
    correct = sum(r["verdict"] == "correct" for r in ins) + oos_ok
    cite_hit = sum(r["cite_hit"] for r in ins) / len(ins) if ins else 0.0
    refused = [r["id"] for r in ins if r["coverage"] == "none"]
    print(f"golden correct: {correct}/80")
    print(f"cite_hit: {cite_hit:.3f}")
    print(f"false refusals: {refused}")

    if correct < MIN_GOLDEN_CORRECT:
        failures.append(f"golden correct {correct} < {MIN_GOLDEN_CORRECT}")
    if cite_hit < MIN_CITE_HIT:
        failures.append(f"cite_hit {cite_hit:.3f} < {MIN_CITE_HIT}")
    if refused:
        failures.append(f"false refusals: {refused}")

    if failures:
        print("\nGATE FAILED")
        for f in failures:
            print(f" - {f}")
        return 1
    print("\nGATE PASSED")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run_file", type=Path)
    sys.exit(report(jsonl(parser.parse_args().run_file)))