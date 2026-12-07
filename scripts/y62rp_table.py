import json
from pathlib import Path
R = json.load(open("runs/e597loop/record_v_launcher.json"))
lines = ["board | parts | big | launcher moved | launcher max big dist | best pipeline variant (moved)"]
far = 0
exact = 0
for r in R:
    la = r["variants"]["launcher"]
    bm = la.get("big_moved", {})
    mx = max(bm.values()) if bm else 0
    if mx > 5:
        far += 1
    bv = r["best_variant"]
    bmv = r["variants"][bv]["moved"] if bv else None
    if bmv == 0:
        exact += 1
    lines.append("%s | %s | %d | %s | %.1f | %s (%s)" % (r["board"][:28], la.get("parts"), r["n_big"], la.get("moved"), mx, bv, bmv))
lines.append("boards launcher biggest-part >5mm apart: %d of %d; record matched exactly by a no-CC variant: %d" % (far, len(R), exact))
Path("runs/e597loop/table.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[-1:]))
cc = sum(1 for r in R if r["variants"]["launcher"].get("moved") == 0)
print("launcher moved 0:", cc)
print("best variants:", {k: sum(1 for r in R if r["best_variant"] == k) for k in ("state0", "icm4", "spread0", "spread3")})
