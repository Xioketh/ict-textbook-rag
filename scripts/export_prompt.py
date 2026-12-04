import json
from pathlib import Path

path = next(Path("eval/scorecards").glob("best-p6__*.json"))
prompt = json.loads(path.read_text(encoding="utf-8"))["system_prompt"]

out = Path("app/prompts/system_v3.txt")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(prompt, encoding="utf-8")
print(f"Wrote {out} ({len(prompt)} chars)")