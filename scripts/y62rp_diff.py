"""pcb-y62rp: record's picked layout v launcher's placer layout (and 4 pipeline variants), per board. Placement only."""
import json, sys, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L

V10 = L.V10
OUT = ROOT / "runs/e597loop"
OUT.mkdir(parents=True, exist_ok=True)
W = ROOT / "runs/y62rp"
VARIANTS = {"state0": ["--channel", "1", "--spread", "2"],
            "icm4": ["--channel", "1", "--spread", "2", "--ic-margin", "4"],
            "spread0": ["--channel", "1", "--spread", "0"],
            "spread3": ["--channel", "1", "--spread", "3"]}
LAUNCH = VARIANTS["state0"] + ["--copper-contact"]


def place(S, d, flags):
    d.mkdir(parents=True, exist_ok=True)
    pl = d / "placed.kicad_pcb"
    if not pl.is_file():
        cmd = [sys.executable, "-m", "router.place.placer", str(S / "input.kicad_pcb"), str(S / "fixed.json"), str(pl),
               "--budget-s", "120"] + flags
        subprocess.run(cmd, capture_output=True, text=True, timeout=400, cwd=str(ROOT))
    return pl if pl.is_file() else None


def diff(a, b, big):
    pa, pb = L.poses(a.read_text()), L.poses(b.read_text())
    mv, bm, rot = [], {}, []
    for r in pa:
        if r not in pb:
            continue
        d = ((pa[r][0] - pb[r][0]) ** 2 + (pa[r][1] - pb[r][1]) ** 2) ** 0.5
        if d > 0.01:
            mv.append(r)
        if abs((pa[r][2] - pb[r][2] + 180) % 360 - 180) > 0.5:
            rot.append(r)
        if r in big:
            bm[r] = round(d, 2)
    return {"parts": len(pa), "moved": len(mv), "rot": len(rot), "big_moved": bm}


res = []
for board in sorted(p.name for p in OUT.parent.parent.joinpath("runs/e595-repair/out").iterdir()) if False else sorted(
        p.name for p in (ROOT / "runs/e595-repair/out").iterdir() if p.is_dir()):
    S = V10 / board / "place"
    rec = ROOT / "runs/e595-repair/out" / board / "placed.kicad_pcb"
    src = "out"
    if board in ("clock_cb2", "NavigationThing_NavigationThing"):
        rec, src = S / "placed.kicad_pcb", "v10-place"
    try:
        big = L.big_parts(S / "input.kicad_pcb", S / "fixed.json")
    except Exception as e:
        big = {}
    row = {"board": board, "record_src": src, "n_big": len(big), "variants": {}}
    for name, fl in list(VARIANTS.items()) + [("launcher", LAUNCH)]:
        pl = place(S, W / board / name, fl)
        row["variants"][name] = diff(rec, pl, big) if pl else {"err": "placer failed"}
    ok = {k: v["moved"] for k, v in row["variants"].items() if "moved" in v and k != "launcher"}
    row["best_variant"] = min(ok, key=ok.get) if ok else None
    res.append(row)
    (OUT / "record_v_launcher.json").write_text(json.dumps(res, indent=1))
print(len(res))
