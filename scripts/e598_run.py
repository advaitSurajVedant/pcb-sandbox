import subprocess, sys, os
B = "runs/e597loop/out/"
arms = {
 "kitspace_USB-C-Screen-Adapter-LDR6023SS": ["RECORD-r0", "C006-r0", "C012-r0", "C014-r0"],
 "FlashProgrammer_flash_programmer": ["RECORD-r0", "OWN-r0", "C007-r0"],
}
for b, al in arms.items():
    for a in al:
        d = B + b + "/" + a
        o = f"runs/e598/{b}/{a}"
        os.makedirs(o, exist_ok=True)
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "/routed.kicad_pcb",
                            "--input", d + "/placed.kicad_pcb", "--json", o + "/autopsy.json"],
                           capture_output=True, text=True)
        open(o + "/out.txt", "w").write(r.stdout + r.stderr)
        print(b[:8], a, r.returncode, len(r.stdout))
