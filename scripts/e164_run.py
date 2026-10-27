"""E164 step 1: planner-only run (e136 plan, no Freerouting) on pool boards, then per-net features and harm labels.
usage: e164_run.py <parallel> [timeout_s]   Out: runs/builder/e164/<board>/{plan.kicad_pcb,nets.json}; prints one line per board.
Harm label of a net = number of 'wires' opens of the plan whose blockers list it (autopsy blame, top 6 per open).
Features (before routing): pads, straight length of its ratsnest, crossings of its ratsnest lines with other nets',
bus group (name stem), layer count. Crossing rank = by crossings desc."""
import json, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
import autopsy as A


def stem(n):
    return re.sub(r"[\d_\-\[\]\(\)]+$", "", n.split("/")[-1]) or n


def one(job):
    name, to = job
    w = root / "runs/builder/e164" / name
    w.mkdir(parents=True, exist_ok=True)
    src = Path.home() / "pcb-data/pcbench" / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    t = time.monotonic()
    res = {"board": name}
    try:
        r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e136", str(w / "input.kicad_pcb"),
                            str(w / "plan.kicad_pcb"), "-", "900"], cwd=root, capture_output=True, text=True, timeout=to)
        res.update(json.loads(r.stdout.strip().splitlines()[-1]))
        res = {k: res.get(k) for k in ("board", "connections", "left", "vias")}
        d = A.autopsy(w / "plan.kicad_pcb", w / "input.kicad_pcb")
        bi = A.parse_board(w / "input.kicad_pcb")
        segs = A.ratsnest(bi, max_pads=5000)
        names = bi["nets"]
        feats = {}
        for s in segs:
            nm = names[s[4]] if isinstance(s[4], int) else s[4]
            f = feats.setdefault(nm, {"conns": 0, "len": 0.0, "cross": 0, "pads": 0})
            f["conns"] += 1
            f["len"] += ((s[2] - s[0]) ** 2 + (s[3] - s[1]) ** 2) ** 0.5
        for i, a in enumerate(segs):
            for b in segs[i + 1:]:
                if a[4] != b[4] and A._seg_cross(a, b):
                    for s in (a, b):
                        nm = names[s[4]] if isinstance(s[4], int) else s[4]
                        feats[nm]["cross"] += 1
        for p in bi["pads"]:
            if p[7]:
                nm = names[p[7]]
                if nm in feats:
                    feats[nm]["pads"] += 1
        nl = len(d.get("layers") or [])
        harm = {}
        for o in d["list"]:
            if o["class"] == "wires":
                for k in o["blockers"]:
                    harm[k] = harm.get(k, 0) + 1
        for nm, f in feats.items():
            f.update(len=round(f["len"], 1), group=stem(nm), layers=nl, harm=harm.get(nm, 0))
        res.update(opens=d["opens"], classes=d["classes"], score=d["live"]["score"], wires_opens=d["classes"]["wires"])
        json.dump(feats, open(w / "nets.json", "w"))
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:200]
    res["wall_s"] = round(time.monotonic() - t, 1)
    return res


if __name__ == "__main__":
    par = int(sys.argv[1])
    to = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    pool = json.load(open(root / "runs/builder/e164/pool.json"))
    if len(sys.argv) > 3:
        a, b = sys.argv[3].split(":")
        pool = pool[int(a):int(b)]
    with ThreadPoolExecutor(par) as ex:
        for r in ex.map(one, [(p["board"], to) for p in pool]):
            print(json.dumps(r), flush=True)
