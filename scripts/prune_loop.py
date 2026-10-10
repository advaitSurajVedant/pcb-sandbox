"""pcb-3yu: replay the evaluator's legal-completion prune loop (eval/metrics.py:360-378) with no cap of 30.

usage: python3 scripts/prune_loop.py <routed> <input> <out.jsonl> [<origin.kicad_pcb>] [--max-rounds N] [--max-s S]
No refill between rounds, exactly as the evaluator (it strips the fill of zones named in an error, never refills).
Own copper = copper whose geometry fingerprint is not in <origin> (the last Freerouting import). Prints one JSON line.
"""
import argparse
import copy
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())

from eval import drc, geom, metrics, sexpr  # noqa: E402


def fp_of(c):
    lay = geom.layers_of(c)[0] if sexpr.head(c) != "via" else "via"
    pts = sorted((round(x, 3), round(y, 3)) for x, y in geom.copper_points(c))
    w = sexpr.find(c, "width") or sexpr.find(c, "size")
    return (sexpr.head(c), lay, tuple(pts), round(float(w[1]), 3) if w is not None else None)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("routed")
    ap.add_argument("input")
    ap.add_argument("out")
    ap.add_argument("origin", nargs="?")
    ap.add_argument("--max-rounds", type=int, default=150)
    ap.add_argument("--max-s", type=float, default=480)
    a = ap.parse_args()
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))  # CPUs 8-15,24-31 (children inherit)
    inp, t0 = Path(a.input), time.monotonic()
    tree = sexpr.parse_file(a.routed)
    metrics._normalize_uuids(tree)
    floor, old = metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp))
    origin = None
    if a.origin:
        origin = {fp_of(c) for c in geom.copper(sexpr.parse_file(a.origin))}
    own_uuid = {geom.uuid_of(c) for c in geom.copper(tree) if origin is not None and fp_of(c) not in origin}
    rows = []
    with tempfile.TemporaryDirectory(prefix="prune-") as tds:
        td = Path(tds)
        legal = copy.deepcopy(tree)
        rounds, deleted_total, converged = 0, 0, False
        r = drc.run(metrics._write(legal, td / "r0.kicad_pcb"), rules_from=inp,
                    severity_overrides=metrics.POLICY, return_report=True)
        while True:
            own = metrics.own_checks(legal, floor, old)
            bad = metrics._bad_uuids(r["report"]) | {o["uuid"] for o in own if o["uuid"]}
            n_err, err_types = metrics._error_count(r)
            cu = {geom.uuid_of(c) for c in geom.copper(legal)}
            zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone")
                     if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
            bad_cu, bad_zones = bad & cu, bad & zones
            rows.append({"round": rounds, "errors": n_err, "types": err_types, "own_checks": len(own),
                         "unconnected_raw": r["unconnected"], "copper_named": len(bad_cu),
                         "zones_named": len(bad_zones), "named_fallback": len(bad_cu & own_uuid),
                         "s": round(time.monotonic() - t0, 1)})
            if not bad_cu and not bad_zones:
                converged = True
                break
            if rounds >= a.max_rounds or time.monotonic() - t0 > a.max_s:
                break
            rounds += 1
            legal[:] = [c for c in legal
                        if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad_cu)]
            for z in sexpr.children(legal, "zone"):
                if geom.uuid_of(z) in bad_zones:
                    z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
            deleted_total += len(bad_cu)
            r = drc.run(metrics._write(legal, td / f"r{rounds}.kicad_pcb"), rules_from=inp,
                        severity_overrides=metrics.POLICY, return_report=True)
        u = metrics.unconnected(legal, inp, td, "final")["unconnected"]
        metrics._write(legal, Path(a.out).with_suffix(".legal.kicad_pcb"))
    Path(a.out).write_text("".join(json.dumps(x) + "\n" for x in rows))
    first_types = rows[0]["types"]
    print(json.dumps({"rounds": rounds, "converged": converged, "deleted": deleted_total,
                      "deleted_fallback": sum(x["named_fallback"] for x in rows),
                      "own_total": len(own_uuid), "unconnected_final": u, "errors_first": rows[0]["errors"],
                      "types_first": first_types, "types_last": rows[-1]["types"],
                      "s": round(time.monotonic() - t0, 1)}))


main()
