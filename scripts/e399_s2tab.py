"""E399 step 2: table of start counts and misread link classes from runs/builder/e399/s2runs/*.fr.log."""
import json, re, statistics, sys
from pathlib import Path
sys.argv = ["x"]
R = Path("runs/builder/e399/s2runs")
old = json.load(open("runs/builder/e399/classes.json"))
oc = {}
for k, v in old.items():
    for l in v["links"]:
        oc[(k.replace("/", "_"), frozenset((l["a"], l["b"])))] = l["class"]
CL = ["xp_or_pour", "via_end", "padpad_wire", "padpad_nocopper"]
def cls(win, a, b):
    if "via" in (a, b): return "via_end"
    if a.startswith("XP") or b.startswith("XP") or "conductionarea" in (a, b): return "xp_or_pour"
    o = oc.get((win, frozenset((a, b))))
    return "padpad_nocopper" if o == "pad_pad_no_copper_in_win" else "padpad_wire"
def parse(t):
    m = re.search(r"could not be routed.*?(?=\n20\d\d-)", t, re.S)
    out = []
    for ln in (m.group(0).splitlines() if m else []):
        a = re.match(r"\s+- (\S+)\s+->\s+(\S+)", ln)
        if a: out.append((a.group(1), a.group(2)))
    return out
rows, tot = [], dict.fromkeys(CL, 0)
lines = ["| window | start r1 | r2 | r3 | median | xp/pour | via | pad-pad wire | pad-pad none | links (3 runs) |", "|---|---|---|---|---|---|---|---|---|---|"]
for w in ["Nunchuk_w1", "Aleste_w2", "PSLab_w0", "PSLab_w1", "PSLab_w2"]:
    st, c = [], dict.fromkeys(CL, 0)
    for k in (1, 2, 3):
        f = R / f"{w}_r{k}.fr.log"
        if not f.exists(): st.append(None); continue
        t = f.read_text()
        m = re.search(r"for (\d+) unrouted", t)
        st.append(int(m.group(1)) if m else -1)
        for a, b in parse(t): c[cls(w, a, b)] += 1
    ok = [s for s in st if s is not None]
    med = statistics.median(ok) if ok else None
    for x in CL: tot[x] += c[x]
    lines.append(f"| {w} | {st[0]} | {st[1]} | {st[2]} | {med} | " + " | ".join(str(c[x]) for x in CL) + f" | {sum(c.values())} |")
lines.append("| total | | | | | " + " | ".join(str(tot[x]) for x in CL) + f" | {sum(tot.values())} |")
print("\n".join(lines))
open("runs/builder/e399/s2_table.md", "w").write("\n".join(lines) + "\n")
