"""E279 s5: kept side-by-side mm per arm (tools/autopsy.py bundles). Prints tail of each."""
import subprocess
D = "runs/builder/e279/d/"
for b in ("srambo", "karabas"):
    for t in ("off", "on"):
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", D + b + "/on/alone_in.kicad_pcb",
                            "--routed", D + b + "/" + t + "/routed.kicad_pcb"], capture_output=True, text=True)
        open(D + b + "_" + t + "_bundles.txt", "w").write(r.stdout + r.stderr)
        print(b, t, r.stdout.strip().splitlines()[-3:] if r.stdout.strip() else r.stderr[-200:])
