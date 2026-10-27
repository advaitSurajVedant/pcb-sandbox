"""E169 step 2: full v41 (=current tree) runs on ExG, P8000, wavegen under the e13 budget, pool of 3.
usage: e169_full.py -> runs/builder/e169/full/<short>/ and runs/builder/e169/full.json (informational)"""
import json, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
from eval import metrics, drc
OUT = Path("runs/builder/e169/full").resolve()
SUITE = Path("eval/suites/rs/dev-v2-rs2")
BOARDS = {"ExG": ("pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", 1149),
          "P8000": ("pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", 1089),
          "wavegen": ("pcbench__wavegen_waveform-generator", 600)}
PROJ = (".kicad_pro", ".kicad_dru", ".designer.json", ".layout.json")


def one(item):
    short, (bid, bud) = item
    d = OUT / short
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    inp = d / "input.kicad_pcb"
    shutil.copyfile(Path.home() / "pcb-data/pcbench" / bid[len("pcbench__"):] / "unrouted.kicad_pcb", inp)
    for e in PROJ + (".required.json", ".rules.json"):
        s = SUITE / bid / ("input" + e)
        if s.exists():
            shutil.copyfile(s, inp.with_suffix(e) if e.count(".") == 1 else d / ("input" + e))
    out = d / "routed.kicad_pcb"
    t = time.time()
    with open(d / "candidate.log", "w") as lg:
        try:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(inp), str(out), str(bud), "1"],
                           stdout=lg, stderr=subprocess.STDOUT, timeout=bud + 120)
        except subprocess.TimeoutExpired:
            pass
    wall = round(time.time() - t)
    res = {"board": short, "budget_s": bud, "wall_s": wall, "routed": out.exists()}
    if out.exists():
        for e in PROJ:
            if inp.with_suffix(e).exists():
                shutil.copyfile(inp.with_suffix(e), out.with_suffix(e))
        r = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
        viol = r["report"]["violations"]
        kind = {"track_track": 0, "track_pad": 0, "track_width": 0, "other": 0}
        for v in viol:
            if v["severity"] != "error":
                continue
            ds = sorted(i["description"].split()[0] for i in v["items"])
            if v["type"] == "clearance":
                kind["track_track" if ds == ["Track", "Track"] else "track_pad" if ds == ["Pad", "Track"] else "other"] += 1
            elif "width" in v["type"]:
                kind["track_width"] += 1
            else:
                kind["other"] += 1
        res.update({"opens": r["unconnected"], "shorts": r["shorts"], "errors": r["errors"], "kinds": kind})
    lines = [ln for ln in (d / "candidate.log").read_text(errors="replace").splitlines() if ln.startswith("{")]
    if lines:
        res["info"] = lines[-1][:1500]
    return res


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        rs = list(ex.map(one, BOARDS.items()))
    (OUT.parent / "full.json").write_text(json.dumps(rs, indent=1))
    for r in rs:
        print({k: v for k, v in r.items() if k != "info"})
