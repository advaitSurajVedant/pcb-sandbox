"""pcb-koml [measure] (informational): class the dropped groups of LED_port-status (place-v2) from the stored
pcb-w2nj runs (runs/builder/led-open/run-r1|r2: keep/pre_fallback, keep/pre_cleanup). No fallback replay: only the
cleanup's own DRC rounds on a copy of pre_cleanup, as scripts/led_open_classes.py does. Same classes as
fb_deleted_board.py. Writes runs/builder/fb-deleted/rows/place-v2__LED_port-status_LED_port-status.json."""
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from eval import drc, geom, metrics, sexpr  # noqa: E402
from fb_deleted_board import klass, vio_info  # noqa: E402
from router.fr_keepout import fallback, keepout  # noqa: E402

LED = ROOT / "runs/builder/led-open"
OUT = ROOT / "runs/builder/fb-deleted"


def main():
    row = {"suite": "place-v2", "board": "LED_port-status_LED_port-status", "dir": "runs/builder/led-open",
           "witness": "n/a (stored pre_fallback/pre_cleanup of pcb-w2nj)", "record_before": [None, 31, None],
           "replays": []}
    for k, rn in enumerate(("r1", "r2")):
        d = LED / f"run-{rn}"
        inp = d / "in.kicad_pcb"
        work = OUT / "work" / f"led-{rn}"
        work.mkdir(parents=True, exist_ok=True)
        pre_fb, pre_cl = d / "keep/pre_fallback.kicad_pcb", d / "keep/pre_cleanup.kicad_pcb"
        rc = work / "replay.kicad_pcb"
        shutil.copy(pre_cl, rc)
        shutil.copy(inp.with_suffix(".kicad_pro"), rc.with_suffix(".kicad_pro"))
        minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
        p = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/fb_used_clr.py"), str(inp),
                            str(minima["min_clearance"])], capture_output=True, text=True)
        used = json.loads(p.stdout.strip().splitlines()[-1])
        row["used"] = used
        rounds = []

        def run_drc(path):
            r = drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
            rounds.append(r["report"])
            return r
        before = fallback.copper_fps(pre_fb)
        cl = fallback.drop_named_own(rc, before, run_drc, time.monotonic() + 1e9)
        cl.pop("last", None)
        tree = sexpr.parse_file(pre_cl)
        metrics._normalize_uuids(tree)
        own = {geom.uuid_of(c) for c in geom.copper(tree) if fallback._fp(c) not in before}
        nets = metrics.item_nets(tree)
        grp = fallback.own_groups(tree, own, nets)
        remaining, groups_out = set(own), []
        for ri, rep in enumerate(rounds):
            named = metrics._bad_uuids(rep) & remaining
            if not named:
                break
            gids = {grp[n] for n in named}
            gone = {u for u in remaining if grp.get(u) in gids}
            remaining -= gone
            for gid in gids:
                mine = {u for u in gone if grp.get(u) == gid}
                vs = [vio_info(v, mine, own, tree, nets) for v in rep.get("violations") or []
                      if v.get("items") and v.get("severity") in ("error", "exclusion")
                      and {i.get("uuid") for i in v["items"]} & mine]
                cls = [klass(x, used["used_mm"]) for x in vs]
                c = Counter(cls).most_common()
                g = "U" if (not c or (len(c) > 1 and c[0][1] == c[1][1])) else c[0][0]
                groups_out.append({"round": ri + 1, "group": f"{ri + 1}.{len(groups_out)}",
                                   "net": nets.get(next(iter(mine)), ""), "n_items": len(mine), "class": g,
                                   "viol": vs[:8], "n_viol": len(vs), "vclasses": dict(Counter(cls))})
        row["replays"].append({"k": k, "s": None, "cleanup": cl, "deleted_conn": None, "end_left_s": None,
                               "groups": groups_out, "source": f"stored {rn}"})
        shutil.rmtree(work, ignore_errors=True)
    (OUT / "rows").mkdir(parents=True, exist_ok=True)
    (OUT / "rows" / "place-v2__LED_port-status_LED_port-status.json").write_text(json.dumps(row))
    print(json.dumps({"used": row["used"]["used_mm"], "reps": [dict(Counter(g["class"] for g in r["groups"]))
                                                                for r in row["replays"]]}))


if __name__ == "__main__":
    main()
