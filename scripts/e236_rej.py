import json
for a in ("K", "D"):
    for b in json.load(open(f"runs/builder/e236/{a}/laid_report.json"))["bundles"]:
        print(a, b["wires"], b["laid"], str(b["fails"])[:110])
