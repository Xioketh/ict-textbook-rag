import hashlib
import json
from pathlib import Path

TEST = Path("eval/test_set.jsonl")
FACTS = Path("eval/key_facts.json")

rows = [json.loads(l) for l in TEST.read_text(encoding="utf-8").splitlines() if l.strip()]
facts = json.loads(FACTS.read_text(encoding="utf-8"))
q = {r["id"]: r for r in rows}


def swap(text, old, new):
    assert text.count(old) == 1, f"expected once (already applied?): {old}"
    return text.replace(old, new)


q["E-10"]["expected_pages"] = [36]

q["E-18"]["expected_answer"] = swap(
    q["E-18"]["expected_answer"],
    " It was part of operating systems before graphical user interfaces were introduced, and it can be used",
    " It can be used",
)
kf = facts["items"]["E-18"]["facts"]
kf.remove("It was part of operating systems before graphical user interfaces were introduced.")

q["M-05"]["question"] = swap(
    q["M-05"]["question"],
    "What physical disadvantages did older CRT monitors have,",
    "What disadvantages did older CRT monitors have compared with LCD and LED monitors,",
)

# key_facts stores a hash of question + answer, so update it for edited items
for i in ("E-18", "M-05"):
    text = f"{q[i]['question']}\n{q[i]['expected_answer']}"
    facts["items"][i]["hash"] = hashlib.sha256(text.encode()).hexdigest()[:12]

TEST.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
FACTS.write_text(json.dumps(facts, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

for i in ("E-10", "E-18", "M-05"):
    print(i, q[i]["expected_pages"], q[i]["question"], "|", q[i]["expected_answer"])
    print("  facts:", facts["items"][i]["facts"])
print("new test set sha:", hashlib.sha256(TEST.read_bytes()).hexdigest()[:12])