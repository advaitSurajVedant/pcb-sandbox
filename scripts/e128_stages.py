import json, subprocess, os
os.chdir("/home/advait/pcb-sandbox")
D = os.path.abspath("runs/wt/e12-busvias-screen/runs/eval/bus-vias@v1-e12-r1/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0")
out = {}
for f in ["core_stage.kicad_pcb", "fr-work/board.kicad_pcb", "fr-work/p2-out-0.kicad_pcb", "fr-work/p2-out-1.kicad_pcb", "routed.kicad_pcb"]:
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", D + "/" + f, "--input", D + "/input.kicad_pcb"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout[:r.stdout.index("\n  ")] if False else r.stdout.split("\n\n")[0]) if False else None
    except Exception:
        d = None
    open("runs/builder/e128/" + f.replace("/", "_") + ".txt", "w").write(r.stdout)
    lines = r.stdout.splitlines()
    try:
        s = r.stdout[r.stdout.index("{"):]
        end = 0; depth = 0
        for i, ch in enumerate(s):
            if ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1; break
        d = json.loads(s[:end])
        out[f] = {"opens": d["opens"], "classes": d["classes"]}
    except Exception as e:
        out[f] = "err " + str(e) + r.stderr[-200:]
json.dump(out, open("runs/builder/e128/stage_counts.json", "w"), indent=1)
print(json.dumps(out))
