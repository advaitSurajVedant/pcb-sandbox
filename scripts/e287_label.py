"""E287 step 1: label which connections end blocked by other nets' wires, for ONE designers' board (informational).
Pipeline: plain Freerouting run = v40 stage 1 only (read, rules, freerouting, import: v40's --mask-clearance --grid-net-width,
no reroute/stitch/fallback and none of the later flags), then the autopsy cause per open connection; one row per input connection
(net + pad pair) with label = open that ends 'wires'; pre-route features.
usage: python3 scripts/e287_label.py <board name in ~/pcb-data/pcbench> [budget_s] [--force]
Output: runs/builder/e287/labels/<board>.json {board, run_s, connections, opens, wires, classes, unmatched, rows:[{net,a,b,cls,
label, length, cross, dens, layers, bundle}]}; work files in runs/builder/e287/work/<board>."""
import importlib.util, json, math, os, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "runs/builder/e287"
STAGE1 = ["--mask-clearance", "--grid-net-width", "--no-reroute", "--no-stitch", "--no-fallback"]


def load_ap():
    spec = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
    ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
    return ap


def main():
    name = sys.argv[1]
    force = "--force" in sys.argv
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    outf = OUT / "labels" / (name + ".json")
    outf.parent.mkdir(parents=True, exist_ok=True)
    if outf.exists() and not force:
        print(name, "exists"); return
    res = {"board": name}
    try:
        ap = load_ap()
        d = OUT / "work" / name
        d.mkdir(parents=True, exist_ok=True)
        src = Path.home() / "pcb-data/pcbench" / name
        shutil.copyfile(src / "unrouted.kicad_pcb", d / "input.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            for s in (src / ("unrouted" + ext), src / ("input" + ext)):
                if s.exists():
                    shutil.copyfile(s, d / ("input" + ext)); break
        inp = d / "input.kicad_pcb"
        bi = ap.parse_board(inp)
        segs = ap.ratsnest(bi, max_pads=5000)
        res["connections"] = len(segs)
        bud = int(a[0]) if a else int(min(600, max(120, 60 + 2 * len(segs))))
        env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
        t0 = time.time()
        rr = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(inp), str(d / "routed.kicad_pcb"), str(bud), "0"] + STAGE1,
                            capture_output=True, text=True, cwd=ROOT, env=env)
        res["run_s"] = round(time.time() - t0, 1)
        res["budget_s"] = bud
        (d / "run.log").write_text(rr.stdout[-3000:] + "\n" + rr.stderr[-3000:])
        if not (d / "routed.kicad_pcb").exists():
            raise RuntimeError("run produced no board (exit %s)" % rr.returncode)
        rep = ap.autopsy(str(d / "routed.kicad_pcb"), str(inp), crossings_budget=0)
        res["opens"] = rep["opens"]
        res["classes"] = rep["classes"]
        opens = rep["list"]
        # bundles (pins next to each other at both ends)
        found = ap.find_bundles(bi, str(inp), segs)
        bnets = {bi["nets"][n] if isinstance(n, int) else n for f in found for n in f["nets"]}
        pads = [(p[0], p[1]) for p in bi["pads"]]
        rows, used = [], set()
        for i, s in enumerate(segs):
            nm = bi["nets"][s[4]]
            L = math.hypot(s[2] - s[0], s[3] - s[1])
            nc = sum(1 for j, t in enumerate(segs) if j != i and t[4] != s[4] and ap._seg_cross(tuple(s[:4]) + (0,), tuple(t[:4]) + (1,)))
            dens = sum(1 for (x, y) in pads if min(math.hypot(x - s[0], y - s[1]), math.hypot(x - s[2], y - s[3])) < 3.0)
            cls = None
            for k, o in enumerate(opens):
                if k in used or o["net"] != nm:
                    continue
                m1 = math.hypot(o["a"][0] - s[0], o["a"][1] - s[1]) + math.hypot(o["b"][0] - s[2], o["b"][1] - s[3])
                m2 = math.hypot(o["a"][0] - s[2], o["a"][1] - s[3]) + math.hypot(o["b"][0] - s[0], o["b"][1] - s[1])
                if min(m1, m2) < 0.1:
                    cls = o["class"]; used.add(k); break
            rows.append({"net": nm, "a": [round(s[0], 3), round(s[1], 3)], "b": [round(s[2], 3), round(s[3], 3)], "cls": cls,
                         "label": cls == "wires", "length": round(L, 2), "cross": nc, "dens": dens, "layers": len(bi["layers"]),
                         "bundle": nm in bnets})
        res["unmatched"] = len(opens) - len(used)
        res["unmatched_wires"] = sum(1 for k, o in enumerate(opens) if k not in used and o["class"] == "wires")
        res["wires"] = rep["classes"].get("wires", 0)
        res["rows"] = rows
    except Exception as e:
        res["error"] = (type(e).__name__ + ": " + str(e))[:300]
    outf.write_text(json.dumps(res))
    print(name, "conn", res.get("connections"), "opens", res.get("opens"), "wires", res.get("wires"), "run_s", res.get("run_s"), res.get("error", ""))


if __name__ == "__main__":
    main()
