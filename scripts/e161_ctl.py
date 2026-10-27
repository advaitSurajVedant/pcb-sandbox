import json
R = "runs/e143/v40x2/pcbench__"
for b in ("kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB"):
    lines = [x for x in open(R + b + "/log.json").read().splitlines() if x.strip()]
    d = json.loads(lines[-1])
    print(b[:18], d.get("budget_s"), "retry_final", d.get("retry_final"), "pour_after", d.get("pour", {}).get("after"), "total", d.get("total_s"))
