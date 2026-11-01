"""E308 (arm A: ungated lanes exported whole as fix wire; arm B: their copper taken off the board; E308_ARM env), launcher copied from e299b. Out: runs/builder/e308/<arm>/<board>/.
usage: e308_launch.py [--dry] [A|B ...]
Was: E299 step 5 (E299_SITE=1 lifts lane nets at open pad sites in round 3; E299_FIXALL=1 exports unstand-in lanes as fixed wire): srambo (lane-ribbon all, 752 s) and karabas-nano (gated, 3674 s) in parallel, rollback rounds 1-3.
Out: runs/builder/e299/<board>/ (routed.kicad_pcb, stages/, run.json: KiCad unconnected, DRC, lanes joined, route s).
usage: e299_launch.py [--dry]"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
B = {"srambo": ("pcbench__srambo_1_srambo_1", "all", 752),
     "karabas": ("pcbench__karabas-nano_karabas-nano-revB", "gated", 3674)}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ENV = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E298_ROLLBACK="1", E298_ROUND2="1", E299_ESCALATE="1", E299_SITE="1", E299_FIXALL="1",
           PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")


def cmd_for(b, arm_ab):
    bid, arm, bud = B[b]
    d = ROOT / "runs/builder/e308" / arm_ab / b
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(bud), "0"] + FLAGS
    c += ["--lane-ribbon", arm, "--lane-keep"]
    if arm == "gated":
        c += ["--lane-gate", str(ROOT / "runs/builder/e284/full" / b / "gate.json")]
    return c, d


def lanes_joined(info_path):
    try:
        j = json.loads(Path(info_path).read_text())
    except Exception:  # noqa: BLE001
        return None
    for k in ("round3", "round2", "rollback"):
        v = (j.get(k) or {})
        if "joined_n" in v:
            return dict(stage=k, joined=v["joined_n"], lanes=v.get("lanes"), open=v.get("open_n"),
                        reverted=v.get("reverted"))
    return None


def finish(b, d, t0, code):
    r = dict(board=b, arm=B[b][1], budget_s=B[b][2], exit=code, route_s=round(time.time() - t0, 1))
    if (d / "routed.kicad_pcb").exists():
        dj = d / "drc.json"
        subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj),
                        str(d / "routed.kicad_pcb")], capture_output=True)
        try:
            j = json.loads(dj.read_text())
            r.update(drc=len(j["violations"]), unconnected=len(j.get("unconnected_items", [])))
        except Exception as e:  # noqa: BLE001
            r["drc_error"] = str(e)[:80]
    r["lanes"] = lanes_joined(d / "log.json")
    (d / "run.json").write_text(json.dumps(r))
    return r


def main():
    arms = [a for a in sys.argv[1:] if a in ("A", "B")] or ["A", "B"]
    cmds = {(a, b): cmd_for(b, a) for a in arms for b in B}
    if "--dry" in sys.argv:
        for (a, b), (c, _) in cmds.items():
            print(a, b, "E308_ARM=" + a, "E299_ESCALATE=1 E298_ROLLBACK=1 E298_ROUND2=1", " ".join(c[4:]))
        return
    procs = {}
    for (a, b), (c, d) in cmds.items():
        d.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            s = FR / B[b][0] / ("input" + ext)
            if s.exists():
                shutil.copy(s, d / ("input" + ext))
        procs[(a, b)] = (subprocess.Popen(c, cwd=ROOT, env=dict(ENV, E308_ARM=a), stdout=open(d / "log.json", "w"), stderr=open(d / "err.log", "w")),
                    time.time(), d)
    for (a, b), (p, t0, d) in procs.items():
        p.wait()
        print(json.dumps(finish(b, d, t0, p.returncode)), flush=True)


if __name__ == "__main__":
    main()
