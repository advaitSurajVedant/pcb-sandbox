"""pcb-8ynd part 1: owner of every open required connection of v29's stored ON routes (no routing; grid A* only).
usage: python3 scripts/owner_v29.py  -> runs/builder/fr-keepout-v29/fixed/owner/<board>.json + summary.json
PINS: no grid path with all tracks removed. WIRES: path only without tracks (blocker nets named). FREE: path on the
board as routed (the router stopped)."""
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

FX = ROOT / "runs/builder/fr-keepout-v29/fixed"
OUT = FX / ("owner-legal" if len(sys.argv) > 1 else "owner")
CASES = ROOT / "runs/builder/pcb-ykr5/step1/cases"
rows = [json.loads(x) for x in open(FX / "on.jsonl")]
T = [r for r in rows if r.get("open")]
EXT = (".kicad_pro", ".kicad_dru")


def grid(src, dst, net, ua, ub, cap=40):
    p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(src), str(dst), net, ua, ub, "0.15", "0.15",
                        "0.3", str(cap), "grid-net-width"] + (["grid-legal"] if len(sys.argv) > 1 else []), capture_output=True, text=True, timeout=cap + 60)
    try:
        return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception:
        return {"ok": False, "error": (p.stderr or p.stdout)[-100:]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    per = {}
    for r in T:
        b, k = r["board"], r["route"]
        d = FX / "on" / b / f"r{k}"
        w = OUT / "work" / b / f"r{k}"
        w.mkdir(parents=True, exist_ok=True)
        routed = d / "routed.kicad_pcb"
        for e in EXT:
            if routed.with_suffix(e).exists() is False and (CASES / b / "input.kicad_pcb").with_suffix(e).exists():
                shutil.copyfile((CASES / b / "input.kicad_pcb").with_suffix(e), routed.with_suffix(e))
        rep = drc.run(routed, severity_overrides=metrics.POLICY, return_report=True)["report"]
        conns = fallback.connections(rep)
        kept = w / "kept.kicad_pcb"
        shutil.copyfile(routed, kept)
        for e in EXT:
            if routed.with_suffix(e).exists():
                shutil.copyfile(routed.with_suffix(e), kept.with_suffix(e))
        stripped = w / "stripped.kicad_pcb"
        subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/place_v11_prep.py"), str(kept), str(stripped),
                        json.dumps(conns)], capture_output=True, text=True)
        info = json.loads(Path(str(stripped) + ".json").read_text())
        for e in EXT:
            if kept.with_suffix(e).exists():
                shutil.copyfile(kept.with_suffix(e), stripped.with_suffix(e))
        log = (d / "log.txt").read_text()
        for (net, ua, ub), inf in zip(conns, info):
            pa, pb = (inf.get("a_pads") or [None])[0], (inf.get("b_pads") or [None])[0]
            rec = {"route": k, "net": net, "a": inf.get("a_refs"), "b": inf.get("b_refs"),
                   "ripup_tried_net": ('"net": "%s"' % net) in log}
            if not (pa and pb):
                rec["owner"] = "NOPAD"
            else:
                o1 = w / "o1.kicad_pcb"
                s = grid(stripped, o1, net, pa, pb)
                if not s.get("ok"):
                    rec["owner"] = "PINS"
                    rec["why"] = str(s)[:160]
                else:
                    kk = grid(kept, w / "o2.kicad_pcb", net, ua, ub)
                    if kk.get("ok"):
                        rec["owner"] = "FREE"
                    else:
                        rec["owner"] = "WIRES"
                        q = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/owner_v29_blk.py"), str(kept),
                                            str(o1), net, "0.15"], capture_output=True, text=True)
                        try:
                            rec["blockers"] = json.loads(q.stdout.strip().splitlines()[-1])["blockers"]
                        except Exception:
                            rec["blockers"] = {"error": (q.stderr or q.stdout)[-80:]}
            per.setdefault(b, []).append(rec)
            print(json.dumps({"board": b[9:30], "route": k, "net": net, "owner": rec["owner"]}), flush=True)
    cnt = collections.Counter(x["owner"] for v in per.values() for x in v)
    for b, v in per.items():
        (OUT / (b + ".json")).write_text(json.dumps(v, indent=1))
    (OUT / "summary.json").write_text(json.dumps(
        {"total": dict(cnt), "boards": {b: [x["owner"] for x in v] for b, v in per.items()}}, indent=1))
    print(dict(cnt))


main()
