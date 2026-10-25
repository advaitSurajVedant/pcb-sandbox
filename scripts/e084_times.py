import re, json
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
out = {}
for r in ("r1", "r2", "r3"):
    for b in boards:
        t = open("runs/eval/fr-keepout@v40-e11-%s/dev-v2-rs2/pcbench__%s/s0/candidate.log" % (r, b)).read()
        s = re.findall(r'"fallback_start_s": ([\d.]+)', t)
        e = re.findall(r'"end_left_s": ([\d.]+)', t)
        out["%s/%s" % (r, b)] = [s[:1], e[:1]]
print(json.dumps(out))
