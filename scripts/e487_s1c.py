"""E487 s1 steps 2-3: replay legalize on C's 01-import and dangling.clean on C's 07-fr-ripup with the bus lock."""
import json, math, shutil, sys, time
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT))
from eval import drc, metrics, sexpr, geom
from router.fr_keepout import legalize, dangling
C = ROOT / "runs/builder/e485/C"; S = C / "stages"; W = ROOT / "runs/builder/e487/work"; W.mkdir(parents=True, exist_ok=True)
plan = json.load(open(ROOT / "runs/builder/e485/plans/C/1efb10c525127ea8.json"))
for s in plan["segments"]:
    if s.get("type") == "fix":
        pa, pb = (round(s["a"][0], 3), round(s["a"][1], 3)), (round(s["b"][0], 3), round(s["b"][1], 3))
        legalize.LOCKED.add((s["layer"], min(pa, pb), max(pa, pb)))
for v in plan["vias"]:
    if v.get("type") == "fix":
        legalize.LOCKED_VIAS.add((round(v["x"], 3), round(v["y"], 3)))
dangling.EXEMPT_SEGS.update(legalize.LOCKED); dangling.EXEMPT_VIAS.update(legalize.LOCKED_VIAS)
KKN = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]


def kk_stats(p):
    t = sexpr.parse_file(p); nm = geom.netmap(t)
    segs = [c for c in t if sexpr.head(c) == "segment" and nm.get(geom.uuid_of(c), "") and "KK" in str(nm.get(geom.uuid_of(c)))]
    return t, nm


def stats(p):
    b = json.loads(json.dumps(0))
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py"); ap = importlib.util.module_from_spec(sp)
    sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
    bb = ap.parse_board(p); n = bb["nets"]
    segs = [t for t in bb["tracks"] if n[t[6]] in KKN]
    vias = [v for v in bb["vias"] if n[v[4]] in KKN]
    mm = sum(math.hypot(t[0] - t[2], t[1] - t[3]) for t in segs)
    return dict(segs=len(segs), mm=round(mm, 1), vias=len(vias), total_tracks=len(bb["tracks"]))


def kk_unconn(p):
    r = drc.run(p, rules_from=C / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)["report"]
    return sum(any("KK" in (i.get("description") or "") for i in u.get("items") or []) for u in r.get("unconnected_items") or [])


out = {}
# step 2/4: legalize with the lock on the import board
b = W / "legal.kicad_pcb"; shutil.copy(S / "01-import.kicad_pcb", b)
t0 = time.time()
out["legalize_before"] = stats(S / "01-import.kicad_pcb"); out["legalize_ref_plain"] = stats(S / "02-legalize.kicad_pcb")
out["legalize_locked_info"] = {k: v for k, v in legalize.legalize(b, C / "input.kicad_pcb").items() if k != "spots"}
out["legalize_locked"] = stats(b); out["legalize_locked_kk_unconn"] = kk_unconn(b)
# step 3: clean replay on 07
d = W / "dang.kicad_pcb"; shutil.copy(S / "07-fr-ripup.kicad_pcb", d)
out["clean_before"] = stats(d)
d2 = W / "dang_plain.kicad_pcb"; shutil.copy(S / "07-fr-ripup.kicad_pcb", d2)
ex_s, ex_v = set(dangling.EXEMPT_SEGS), set(dangling.EXEMPT_VIAS)
dangling.EXEMPT_SEGS.clear(); dangling.EXEMPT_VIAS.clear()
inp = C / "input.kicad_pcb"
out["clean_plain_info"] = dangling.clean(d2, inp, inp, time.monotonic() + 3000)
out["clean_plain"] = stats(d2)
dangling.EXEMPT_SEGS.update(ex_s); dangling.EXEMPT_VIAS.update(ex_v)
out["clean_locked_info"] = dangling.clean(d, inp, inp, time.monotonic() + 3000)
out["clean_locked"] = stats(d)
out["secs"] = round(time.time() - t0)
(ROOT / "runs/builder/e487/s1_replay.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out)[:1800])
