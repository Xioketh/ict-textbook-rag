import json
from pathlib import Path

meta_path = Path("eval/test_set_meta.json")
meta = json.loads(meta_path.read_text(encoding="utf-8"))
meta["human_spot_check_done"] = True
meta["human_spot_check_scope"] = (
    "2026-12-04: E-10, E-18, M-05, O-06 fixes; 10 random golden questions; "
    "guardrail dev and stress expectations. Google Sheet NEEDS HUMAN rows not re-checked."
)
meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8", newline="\n")

for name in ("guardrail_dev", "guardrail_stress"):
    path = Path(f"eval/{name}.jsonl")
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows:
        r["review"] = "human_checked"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                    encoding="utf-8", newline="\n")
    print(name, len(rows), "marked")