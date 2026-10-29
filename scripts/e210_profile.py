"""E210 profile: seconds per stage from traces on disk (first stage's time unknown: 0)."""
import json, glob, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else "runs/e143/e190-full-e180off"
out = {}
for d in sorted(glob.glob(root + "/*")):
    tr = d + "/stages/trace.jsonl"
    if not os.path.exists(tr):
        continue
    rows = [json.loads(l) for l in open(tr)]
    st, prev = [], None
    for r in rows:
        if prev is not None:
            st.append((r["stage"], round(r["t_s"] - prev, 1)))
        prev = r["t_s"]
    out[os.path.basename(d)] = {"total_s": round(rows[-1]["t_s"] - rows[0]["t_s"], 1), "stages": st}
os.makedirs("runs/builder/e210", exist_ok=True)
json.dump(out, open("runs/builder/e210/profile_stages.json", "w"), indent=1)
for b, v in out.items():
    top = sorted(v["stages"], key=lambda x: -x[1])[:3]
    print(b[-28:], v["total_s"], top)
