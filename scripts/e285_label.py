"""E285 step 2: per-bundle label 'Freerouting tangles this bundle when it routes the bundles alone' for ONE designers' board.
Pipeline (E284's, per board): alone_in = input with non-bundle pads netless; lanes = lane_ribbon_lay plan on alone_in (no routing);
off run = Router v40 flags, lanes off, on alone_in; label = scripts/e284_gate.py gate() on those; weight = the designer's
side-by-side mm per bundle, once per wire (autopsy bundles_only); features = E285 step-1 features + copper density.
usage: python3 scripts/e285_label.py <board name in ~/pcb-data/pcbench> [budget_s] [--force]
Output: runs/builder/e285/labels/<board>.json {board, bundles:[{key, label, marked, lanes, wires, pitch, span, nbr, cross,
density, mm, weave_mm}], off_s, budget_s, n_bundles, error?}; work files in runs/builder/e285/work/<board>/s0."""
import importlib.util, json, math, os, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent
OUT = ROOT / "runs/builder/e285"
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]


def cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def budget_for(bi, bundles):
    """seconds for the lanes-off bundle-only run: grows with the bundle pads (the run routes only those nets)."""
    pads = sum(len(b["ends_a"]) + len(b["ends_b"]) for b in bundles)
    return int(min(480, max(120, 60 + 2.0 * pads)))


def features(ap, bi, found):
    spn = [(cen(f["ends_a"]), cen(f["ends_b"])) for f in found]
    pads = [(p[0], p[1], p[7]) for p in bi["pads"]]
    out = []
    for i, f in enumerate(found):
        pit = min(f["pitch_a"], f["pitch_b"])
        nb = 0
        for j, h in enumerate(found):
            if j == i:
                continue
            for pa, pb, ea, eb in ((f["a"], h["a"], f["ends_a"], h["ends_a"]), (f["a"], h["b"], f["ends_a"], h["ends_b"]),
                                   (f["b"], h["a"], f["ends_b"], h["ends_a"]), (f["b"], h["b"], f["ends_b"], h["ends_b"])):
                if pa == pb and min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in ea for q in eb) <= 3 * pit + 1e-6:
                    nb += 1
                    break
        nc = sum(1 for j in range(len(found)) if j != i and cross(spn[i][0], spn[i][1], spn[j][0], spn[j][1]))
        a, b = spn[i]
        L = math.hypot(a[0] - b[0], a[1] - b[1])
        mine = {bi["nets"][n] if isinstance(n, int) else n for n in f["nets"]}
        dens = 0
        for x, y, n in pads:
            if bi["nets"][n] in mine:
                continue
            if ap._pt_seg(x, y, (a[0], a[1], b[0], b[1])) < 2.0:
                dens += 1
        out.append({"wires": f["wires"], "pitch": round(pit, 3), "span": round(L, 1), "nbr": nb, "cross": nc,
                    "density": round(dens / max(L, 1.0), 3)})
    return out


def main():
    name = sys.argv[1]
    force = "--force" in sys.argv
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    outf = OUT / "labels" / (name + ".json")
    outf.parent.mkdir(parents=True, exist_ok=True)
    if outf.exists() and not force:
        print(name, "exists")
        return
    res = {"board": name}
    try:
        spec = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
        ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
        d = OUT / "work" / name / "s0"
        d.mkdir(parents=True, exist_ok=True)
        src = Path.home() / "pcb-data/pcbench" / name
        shutil.copyfile(src / "unrouted.kicad_pcb", d / "input.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            for s in (src / ("unrouted" + ext), src / ("input" + ext)):
                if s.exists():
                    shutil.copyfile(s, d / ("input" + ext)); break
        inp = d / "input.kicad_pcb"
        bi = ap.parse_board(inp)
        found = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
        res["n_bundles"] = len(found)
        if not found:
            outf.write_text(json.dumps(dict(res, bundles=[], off_s=0, budget_s=0)))
            print(name, "no bundles")
            return
        keep = {n for b in found for n in b["nets"]}
        alone = d / "alone_in.kicad_pcb"
        (d / "keep.json").write_text(json.dumps(sorted(keep)))
        subprocess.run(["/usr/bin/python3", str(HERE / "e285_alone.py"), str(inp), str(alone), str(d / "keep.json")],
                       check=True, capture_output=True, text=True, timeout=300)
        for ext in (".kicad_pro", ".kicad_dru"):
            if (d / ("input" + ext)).exists():
                shutil.copyfile(d / ("input" + ext), d / ("alone_in" + ext))
        # lane plan (no routing)
        r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(alone), str(d / "ribbon.kicad_pcb")],
                           capture_output=True, text=True, cwd=ROOT, timeout=300)
        lanes = json.loads(r.stdout.strip().splitlines()[-1])["lanes"]
        (d / "lanes.json").write_text(json.dumps(lanes))
        # lanes-off bundle-only run
        bud = int(a[0]) if a else budget_for(bi, found)
        env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
        t0 = time.time()
        rr = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(alone), str(d / "routed.kicad_pcb"), str(bud), "0"] + V40,
                            capture_output=True, text=True, cwd=ROOT, env=env)
        off_s = round(time.time() - t0, 1)
        (d / "run.log").write_text(rr.stdout[-3000:] + "\n" + rr.stderr[-3000:])
        res.update(off_s=off_s, budget_s=bud)
        if not (d / "routed.kicad_pcb").exists():
            raise RuntimeError("off run produced no board (exit %s)" % rr.returncode)
        # gate (E284 rule), pointed at this board's work dir
        import e284_gate as G
        G.g["E"] = OUT / "work"
        G.S.RUN = G.g["P"].RUN = OUT / "work"
        G.NAMES[name] = name
        gt = G.gate(name, alone, d / "routed.kicad_pcb", d / "lanes.json")
        des = ap._designer(ROOT, name)
        rep = ap.bundles_only(str(alone), designer_path=str(des))
        feats = features(ap, bi, found)
        keys = list(gt.keys())
        assert len(keys) == len(found) == len(rep["list"]), (len(keys), len(found), len(rep["list"]))
        rows = []
        for i, k in enumerate(keys):
            g = gt[k]
            rows.append(dict(key=k, label=bool(g["marked"]), marked=bool(g["marked"]), lanes=g["lanes"], weave_mm=g["weave_mm"],
                             mm=rep["list"][i].get("designer_mm", 0.0), **feats[i]))
        res["bundles"] = rows
    except Exception as e:
        res["error"] = (type(e).__name__ + ": " + str(e))[:300]
    outf.write_text(json.dumps(res, indent=1))
    b = res.get("bundles", [])
    print(name, "bundles", res.get("n_bundles"), "with lanes", sum(1 for x in b if x["lanes"]), "marked", sum(x["marked"] for x in b),
          "off_s", res.get("off_s"), res.get("error", ""))


if __name__ == "__main__":
    main()
