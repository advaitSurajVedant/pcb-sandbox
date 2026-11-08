"""builds router/e453_launch.py from router/e450_launch.py (arms plain / e453, karabas only by default)."""
import re
s = open("router/e450_launch.py").read()
s = s.replace("E450", "E453").replace("e450", "e453")
s = s.replace('for v in ("PCB_E428", "PCB_E428_SHARE", "PCB_E453"):', 'for v in ("PCB_E428", "PCB_E428_SHARE", "PCB_E450", "PCB_E448", "PCB_E453", "PCB_E453_LEAD0"):')
s = s.replace('if arm == "bf":\n        env["PCB_E453"] = "1"  # stage 1: each block\'s nets on one layer\n        env["PCB_E428"] = "1"\n        env["PCB_E428_SHARE"] = f"{share:.4f}"',
              'if arm == "e453":\n        env["PCB_E448"] = "1"; env["PCB_E453"] = "1"; env["PCB_E453_LEAD0"] = "1"')
s = s.replace('if arm == "bf":\n        share, cnt', 'if False:\n        share, cnt').replace('if arm == "bf":\n                share, cnt', 'if False:\n                share, cnt')
s = s.replace('("plain", "bf")', '("plain", "e453")')
open("router/e453_launch.py", "w").write(s)
s = open("router/e453_launch.py").read()
s = s.replace('("PCB_E428", "PCB_E428_SHARE")})', '("PCB_E448", "PCB_E453", "PCB_E453_LEAD0")})')
s = s.replace('    try:  # DRC guarded', '''    try:  # bundle score: side-by-side mm kept and vias in rows (tools/autopsy.py bundles)
        r2 = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(wd / "input.kicad_pcb"), "--routed", str(out)]
                            + (["--designer", str(des)] if des else []), cwd=ROOT, capture_output=True, text=True, timeout=300)
        row["bundle_score"] = r2.stdout.strip()[-400:]
    except Exception as e:
        row["bundle_err"] = str(e)[:80]
    try:  # DRC guarded''', 1)
open("router/e453_launch.py", "w").write(s)
