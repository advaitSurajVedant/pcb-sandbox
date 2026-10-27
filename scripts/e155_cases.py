import sys, json, os
sys.path.insert(0, ".")
from eval import rs_cases
name = rs_cases.resolve("dev-v2-rs")
cs = rs_cases.cases(name, os.path.join(os.environ.get("TMPDIR", "/tmp"), "e155cases"))
print(len(cs), cs[0]["id"], cs[0]["input"])
os.makedirs("runs/builder/e155", exist_ok=True)
json.dump([{"id": c["id"], "input": str(c["input"])} for c in cs], open("runs/builder/e155/cases.json", "w"))
