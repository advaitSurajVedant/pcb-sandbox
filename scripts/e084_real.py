"""E084 s5: finisher plain vs learned with v40's real fallback window (600 - fallback_start_s; Aleste no log value: 60)."""
import json, re, subprocess, sys
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
for r in sys.argv[1:2] or ("r1", "r2", "r3"):
    for b in [boards[int(i)] for i in sys.argv[2:3]] if len(sys.argv) > 2 else boards:
        t = open("runs/eval/fr-keepout@v40-e11-%s/dev-v2-rs2/pcbench__%s/s0/candidate.log" % (r, b)).read()
        s = re.findall(r'"fallback_start_s": ([\d.]+)', t)
        bud = round(600 - float(s[0]), 1) if s else 60.0
        for site in ("plain", "learned"):
            subprocess.run(["uv", "run", "python", "scripts/e084_run.py", b, r, site, str(bud)], timeout=900)
            print("done", b, r, site, bud, flush=True)
