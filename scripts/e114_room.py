"""E114: arm A = each skipped bus net searched alone (16x cap); arm B = the 59 skipped nets laid first, then the others.
usage: /usr/bin/python3 scripts/e114_room.py A|B  -> runs/builder/e114/room_A.json / room_B.json (run one at a time)"""
import collections, json, os, shutil, subprocess, sys, time
from pathlib import Path
os.environ.update(PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16")
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
O = ROOT / "runs/builder/e114"; O.mkdir(parents=True, exist_ok=True)
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
cap = json.load(open(ROOT / "runs/builder/e113/cap.json"))["rows"]
S59 = sorted(n for n, v in cap.items() if v["in59"])
S41 = [n for n in S59 if "no_path_room" in cap[n].get("reason_x16", [])]
TR = O / "trace.jsonl"
os.environ["PCB_CORE_TRACE"] = str(TR)
from router.bundle_core import core, write
from router.bundle_core.__main__ import find_required


class Not:
    def __init__(s, names): s.n = set(names)
    def __contains__(s, x): return x not in s.n


def copy_pro(a, b):
    for ext in (".kicad_pro", ".kicad_dru"):
        if a.with_suffix(ext).exists():
            shutil.copyfile(a.with_suffix(ext), b.with_suffix(ext))


def tr_rows():
    return [json.loads(l) for l in TR.read_text().splitlines()] if TR.exists() else []


def drc(path):
    out = path.with_suffix(".drc.json")
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(path)],
                   capture_output=True, timeout=500)
    c = collections.Counter()
    v = json.load(open(out))["violations"]
    for x in v:
        for it in x.get("items", []):
            s = it.get("description", "")
            if "[" in s and "]" in s:
                c[s[s.index("[") + 1:s.rindex("]")]] += 1
    return len(v), c


def lay(path, only, core_s):
    core.ONLY_NETS = only
    req = find_required(path)
    TR.unlink(missing_ok=True)
    t = time.time()
    lanes, st = core.plan(path, req, core_s)
    return lanes, st, tr_rows(), time.time() - t


arm = sys.argv[1]
if arm == "A":
    os.environ["PCB_E114_ALLDIRECT"] = "1"
if arm == "A":
    rows = {}
    for n in S41:
        lanes, st, tr, sec = lay(src, {n}, 60)
        rows[n] = {"laid": bool(lanes), "lanes": len(lanes), "conns_laid": len({l["conn"] for l in lanes}),
                   "reason": [t["reason"] for t in tr], "nodes": max([t["nodes"] for t in tr] or [0]),
                   "left": st.get("left_reasons"), "sec": round(sec, 1)}
        print(n, rows[n]["laid"], rows[n]["reason"], flush=True)
    json.dump(rows, open(O / "room_A.json", "w"), indent=1)
    print("A laid", sum(r["laid"] for r in rows.values()), "of", len(rows))
elif arm == "B":
    b1 = O / "b1.kicad_pcb"; copy_pro(src, b1)
    lanes, st, tr1, s1 = lay(src, set(S59), 150)
    write.write_lanes(src, b1, lanes, st.pop("vias", []), st.get("via_dims"))
    laid1 = {l["net"] for l in lanes}
    b2 = O / "b2.kicad_pcb"; copy_pro(src, b2)
    lanes2, st2, tr2, s2 = lay(b1, Not(S59), 150)
    write.write_lanes(b1, b2, lanes2, st2.pop("vias", []), st2.get("via_dims"))
    n1, c1 = drc(b1); n2, c2 = drc(b2)
    laid2 = {l["net"] for l in lanes2}
    rows = {n: {"laid1": n in laid1, "reason": [t["reason"] for t in tr1 if t["net"] == n], "drc_b1": c1.get(n, 0)} for n in S59}
    json.dump({"rows": rows, "pass1": {"laid59": len(laid1 & set(S59)), "sec": round(s1), "drc": n1},
               "pass2": {"nets_laid": len(laid2), "sec": round(s2), "drc": n2, "left": st2.get("left_reasons"),
                         "reasons": dict(collections.Counter(t["reason"] for t in tr2))},
               "clean59": sum(1 for n in S59 if n in laid1 and c1.get(n, 0) == 0)}, open(O / "room_B.json", "w"), indent=1)
    print("B pass1 laid59", len(laid1 & set(S59)), "drc", n1, "| pass2 nets", len(laid2), "drc", n2)
