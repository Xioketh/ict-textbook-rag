import json
import re
from pathlib import Path

prompt = Path("app/prompts/system_v3.txt").read_text(encoding="utf-8")


def swap(old, new):
    global prompt
    assert prompt.count(old) == 1, f"expected exactly once: {old!r}"
    prompt = prompt.replace(old, new)


swap("Then set refused to true,", 'Then set coverage to "none",')
swap("give those related facts and clearly say which part is not covered in the textbook.",
     'give those related facts, clearly say which part is not covered in the textbook, and set coverage to "partial".')
swap("Never fill the gap with outside knowledge.",
     'Never fill the gap with outside knowledge. If the excerpts fully answer the question, set coverage to "full".')
swap('{"refused": true or false, ', '{"coverage": "full" or "partial" or "none", ')
Path("app/prompts/system_v4.txt").write_text(prompt, encoding="utf-8")

nb = json.loads(Path("Notebook/06_failure_analysis.ipynb").read_text(encoding="utf-8"))
code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
judge = re.search(r'JUDGE_SYSTEM = """(.*?)"""', code, re.S).group(1)
Path("eval/judge_v1.txt").write_text(judge, encoding="utf-8")
print("Wrote app/prompts/system_v4.txt and eval/judge_v1.txt")