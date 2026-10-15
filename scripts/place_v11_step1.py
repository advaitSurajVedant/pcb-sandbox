"""pcb-qz4q step 1: owner of every open connection on the placement-v4 e9 targets (informational, no routing).
usage: python3 scripts/place_v11_step1.py [board ...]. Writes runs/builder/placement-v11/step1/{causes.tsv,summary.json}
(with board args, causes-<n>.tsv are not merged: run without args, or merge by hand)."""
import collections
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

RUN = ROOT / "runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs"
OUT = ROOT / "runs/builder/placement-v11/step1"
T = ["ThinkerShield_ThinkerShield", "bee-light-measurement-matrix_bee-light-measurement-matrix",
     "fan_controller_fan_controller", "kitspace_USB-C-Screen-Adapter", "bypass_crossmix_bypass_crossmix",
     "FlashProgrammer_flash_programmer", "VariableGainAmplifier", "iCE40-IO_ICE40-IO_Rev_A",
     "LiPoSensor_lipo_sensor", "kitspace_Driverino-Shield", "rgb-strip-controller"]
MW, MC, ME = 0.15, 0.15, 0.3  # floors; gridroute raises them to the netclass values


def grid(src, dst, net, ua, ub, cap=40):
    p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(src), str(dst), net, ua, ub, str(MW),
                        str(MC), str(ME), str(cap)], capture_output=True, text=True, timeout=cap + 30)
    try:
        return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception:
        return {"ok": False, "error": (p.stderr or p.stdout)[-100:]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    names = sorted(x.name for x in RUN.iterdir() if x.is_dir())
    ids = []
    for t in sys.argv[1:] or T:
        m = [n for n in names if n == t] or [n for n in names if n.startswith(t) or t.startswith(n)]
        ids += m[:1]
    for bid in ids:
        d = RUN / bid
        routed, placed = d / "routed.kicad_pcb", d / "place/placed.kicad_pcb"
        w = OUT / bid
        w.mkdir(exist_ok=True)
        r = drc.run(routed, rules_from=placed, severity_overrides=metrics.POLICY, return_report=True)
        conns = fallback.connections(r["report"])
        stripped, kept = w / "stripped.kicad_pcb", w / "r.kicad_pcb"
        shutil.copyfile(routed, kept)
        for ext in (".kicad_pro", ".kicad_dru"):
            for s in (routed.with_suffix(ext), placed.with_suffix(ext)):
                if s.exists():
                    shutil.copyfile(s, kept.with_suffix(ext))
                    break
        p = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/place_v11_prep.py"), str(kept), str(stripped),
                            json.dumps(conns)], capture_output=True, text=True)
        if p.returncode:
            print(p.returncode, len(conns), [ln for ln in p.stderr.splitlines() if "leak" not in ln][-6:])
        info = json.loads(Path(str(stripped) + ".json").read_text())
        for ext in (".kicad_pro", ".kicad_dru"):
            if kept.with_suffix(ext).exists():
                shutil.copyfile(kept.with_suffix(ext), stripped.with_suffix(ext))
        for (net, ua, ub), inf in zip(conns, info):
            pa, pb = (inf.get("a_pads") or [None])[0], (inf.get("b_pads") or [None])[0]
            owner = "NOPAD"
            if pa and pb:
                s = grid(stripped, w / "o1.kicad_pcb", net, pa, pb)
                if not s.get("ok"):
                    owner = "PLACER"
                else:
                    k = grid(kept, w / "o2.kicad_pcb", net, ua, ub)
                    owner = "OTHER" if k.get("ok") else "ROUTER"
            fine = min(inf.get("a_pitch", 99), inf.get("b_pitch", 99)) <= 0.65
            rows.append({"board": bid, "net": net, "a": ",".join(inf.get("a_refs", [])),
                         "b": ",".join(inf.get("b_refs", [])), "owner": owner,
                         "fine_pitch": "yes" if fine else "no",
                         "gap_mm": min(inf.get("a_gap", 99), inf.get("b_gap", 99))})
        print(json.dumps({"board": bid, "n": len(conns),
                          "owners": dict(collections.Counter(x["owner"] for x in rows if x["board"] == bid))}),
              flush=True)
    ks = ["board", "net", "a", "b", "owner", "fine_pitch", "gap_mm"]
    with open(OUT / "causes.tsv", "w") as f:
        f.write("\t".join(ks) + "\n")
        for x in rows:
            f.write("\t".join(str(x[k]) for k in ks) + "\n")
    per = collections.defaultdict(collections.Counter)
    for x in rows:
        per[x["board"]][x["owner"]] += 1
    (OUT / "summary.json").write_text(json.dumps(
        {"total": dict(collections.Counter(x["owner"] for x in rows)),
         "per_board": {k: dict(v) for k, v in per.items()}}, indent=1))


main()
