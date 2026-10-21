"""pcb-e8ir step C: table OFF (pcb-n67j out600) vs ON (pcb-e8ir on600). No routing."""
import json, re, glob, os
R = "runs/builder/"
def rows(p):
    return {json.loads(l)["board"]: json.loads(l) for l in open(p) if l.strip()}
off, on = rows(R+"pcb-n67j/out600.jsonl"), rows(R+"pcb-e8ir/on600.jsonl")
out = ["| board | OFF opens/err/clean/wall | ON opens/err/clean/wall | rip-up log | FR passes OFF/ON |", "|---|---|---|---|---|"]
summ = []
for b, r in on.items():
    o = off.get(b, {})
    def f(x): return f"{x.get('opens')}/{x.get('errors')}/{x.get('clean')}/{x.get('wall')}" if x else "-"
    cl = R+"pcb-e8ir/on600_work/"+b+"/candidate.log"
    lines = [l.strip() for l in open(cl, errors="replace")] if os.path.exists(cl) else []
    info = "no line"
    for l in lines:
        for m in re.finditer(r'"([a-z_]*(?:ripup|rip_up|reserve)[a-z_]*)": *(\{[^{}]*\}|[^,}]*)', l, re.I):
            info = (info + "; " if info != "no line" else "") + (m.group(1) + "=" + m.group(2))[:90]
        if info != "no line":
            break
    n_on = len(glob.glob(R+"pcb-e8ir/on600_work/"+b+"/freerouting_*.log"))
    n_off = len(glob.glob(R+"pcb-n67j/out600_work/"+b+"/freerouting_*.log"))
    out.append(f"| {b.split('__')[1][:28]} | {f(o)} | {f(on[b])} | {info} | {n_off}/{n_on} |")
    summ.append((b, o.get("clean"), r["clean"]))
open(R+"pcb-e8ir/table.md", "w").write("# pcb-e8ir step C (informational)\n\n" + "\n".join(out) + "\n")
print("\n".join(out)[:2500])
print("fixed:", [b for b, a, c in summ if not a and c], "broken:", [b for b, a, c in summ if a and not c])
