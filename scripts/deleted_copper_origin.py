#!/usr/bin/env python3
"""pcb-wi6: which DRC error kinds make the evaluator delete a candidate's copper, and which router stage laid it.

INFORMATIONAL measurement; routes nothing. Replays eval.metrics.tiers()'s pruning loop (eval/metrics.py, the
"legal completion" block) on a COPY of a stored s0 folder with the evaluator's own functions (metrics._bad_uuids,
own_checks, _write, _normalize_uuids, drc.run, metrics.POLICY), recording per deleted item the round, the error
types that named it, and its origin.

  uv run python scripts/deleted_copper_origin.py <stored s0 folder> <out folder>
  uv run python scripts/deleted_copper_origin.py --table <deleted-origin root>      (writes table.tsv)

Origin classes (earliest stage whose STORED output holds the same item: kind, net, layer, end points, width):
  fr_pass1        raw import of fr-work/board.ses into the stored board.kicad_pcb (kicad_py import-ses)
  fr_pass2_rK     fr-work/p2-out-K.kicad_pcb, K = the last reroute round the log marks accepted
  after_pass2     not in either file: stub / stitch / fallback copper (no per-stage file is stored; the log's
                  stub.added, stitch.added, fallback.added are printed in summary.json). Not separable.
legalize / clear_starved only delete, so they lay nothing. A stage with no stored file is never guessed.
"""
from __future__ import annotations

import copy
import json
import math
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, kicad_py, metrics, sexpr  # noqa: E402  (read only)

TOL = 2e-3  # mm


def _width(c) -> float:
    n = sexpr.find(c, "width")
    s = sexpr.find(c, "size") if sexpr.head(c) == "via" else None
    try:
        return float((s or n)[1])
    except (TypeError, ValueError, IndexError):
        return 0.0


def describe(c, nm) -> dict:
    kind = sexpr.head(c)
    pts = geom.copper_points(c)
    lay = geom.layers_of(c)
    return {"kind": kind, "layer": "/".join(lay), "net": geom.net_of(c, nm), "pts": [[round(p[0], 4), round(p[1], 4)] for p in pts],
            "width": round(_width(c), 4), "uuid": geom.uuid_of(c)}


def _same(a: dict, b: dict) -> bool:
    if a["kind"] != b["kind"] or a["layer"] != b["layer"] or a["net"] != b["net"] or abs(a["width"] - b["width"]) > TOL:
        return False
    pa, pb = a["pts"], b["pts"]
    if len(pa) != len(pb):
        return False
    ok = lambda x, y: all(math.dist(p, q) <= TOL for p, q in zip(x, y))  # noqa: E731
    return ok(pa, pb) or ok(pa, pb[::-1])


class Stage:
    def __init__(self, name: str, tree):
        nm = geom.netmap(tree)
        self.name, self.idx = name, {}
        for c in geom.copper(tree):
            d = describe(c, nm)
            self.idx.setdefault((d["kind"], d["net"], d["layer"]), []).append(d)

    def holds(self, d: dict) -> bool:
        return any(_same(d, e) for e in self.idx.get((d["kind"], d["net"], d["layer"]), []))


def stages(s0: Path, work: Path, info: dict) -> tuple[list[Stage], dict]:
    """Stored per-stage boards, earliest first. Pass 1 is rebuilt from board.ses by KiCad's import-ses (no DRC)."""
    fw, ev, out = s0 / "fr-work", {}, []
    ses, base = fw / "board.ses", fw / "board.kicad_pcb"
    if ses.is_file() and base.is_file():
        p1 = work / "pass1.kicad_pcb"
        shutil.copyfile(base, work / "pass1-base.kicad_pcb")
        shutil.copyfile(fw / "board.kicad_pro", work / "pass1-base.kicad_pro") if (fw / "board.kicad_pro").exists() else None
        kicad_py.run("import-ses", work / "pass1-base.kicad_pcb", ses, p1)
        out.append(Stage("fr_pass1", sexpr.parse_file(p1)))
        ev["fr_pass1"] = "fr-work/board.ses imported onto fr-work/board.kicad_pcb"
    rounds = (info.get("reroute") or {}).get("rounds") or []
    acc = [i for i, r in enumerate(rounds) if r.get("accepted")]
    if acc:
        f = fw / f"p2-out-{acc[-1]}.kicad_pcb"
        if f.is_file():
            out.append(Stage(f"fr_pass2_r{acc[-1]}", sexpr.parse_file(f)))
            ev[f"fr_pass2_r{acc[-1]}"] = f"fr-work/{f.name} (last accepted reroute round)"
    ev["reroute_accepted_rounds"] = acc
    return out, ev


def replay(s0: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    work = out / "work"
    work.mkdir(exist_ok=True)
    for n in ("input.kicad_pcb", "input.kicad_pro", "routed.kicad_pcb", "routed.kicad_pro"):
        shutil.copyfile(s0 / n, work / n)
    log = json.loads((s0 / "candidate.log").read_text().strip().splitlines()[-1])
    inp, rtd = work / "input.kicad_pcb", work / "routed.kicad_pcb"
    tree = sexpr.parse_file(rtd)
    nm = geom.netmap(tree)
    assigned = metrics._normalize_uuids(tree)
    td = work / "rounds"
    td.mkdir(exist_ok=True)
    first = rtd if assigned == 0 else metrics._write(tree, td / "routed.kicad_pcb")
    r = drc.run(first, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    floor, old_tracks = metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp))
    own = metrics.own_checks(tree, floor, old_tracks)

    def named(report, own_list):  # uuid -> sorted error types, the same filter as metrics._bad_uuids
        d: dict[str, set] = {}
        for v in report.get("violations") or []:
            if v.get("type") in metrics.ENV_TYPES:
                continue
            if v.get("severity") in ("error", "exclusion") or v.get("excluded"):
                for it in v.get("items") or []:
                    if it.get("uuid"):
                        d.setdefault(it["uuid"], set()).add(v["type"])
        for o in own_list:
            if o["uuid"]:
                d.setdefault(o["uuid"], set()).add("own:" + o["type"])
        return d

    nmap = named(r["report"], own)
    assert set(nmap) == metrics._bad_uuids(r["report"]) | {o["uuid"] for o in own if o["uuid"]}
    legal = copy.deepcopy(tree)
    items, deleted, stripped, rounds = [], 0, 0, 0
    while True:
        cu = {geom.uuid_of(c) for c in geom.copper(legal)}
        zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone") if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
        bad = set(nmap)
        bad_cu, bad_zones = bad & cu, bad & zones
        if not bad_cu and not bad_zones:
            break
        rounds += 1
        if rounds > metrics.MAX_PRUNE_ROUNDS:
            raise drc.DRCError("pruning did not converge")
        for c in geom.copper(legal):
            u = geom.uuid_of(c)
            if u in bad_cu:
                items.append({"round": rounds, "types": sorted(nmap[u]), **describe(c, nm)})
        legal[:] = [c for c in legal if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad_cu)]
        for z in sexpr.children(legal, "zone"):
            if geom.uuid_of(z) in bad_zones:
                z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
        deleted, stripped = deleted + len(bad_cu), stripped + len(bad_zones)
        rr = drc.run(metrics._write(legal, td / f"legal{rounds}.kicad_pcb"), rules_from=inp,
                     severity_overrides=metrics.POLICY, return_report=True)
        nmap = named(rr["report"], metrics.own_checks(legal, floor, old_tracks))
    st, ev = stages(s0, work, log)
    for it in items:
        it["origin"] = next((s.name for s in st if s.holds(it)), "after_pass2")
    with open(out / "items.jsonl", "w") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")
    last = st[-1].name if st else "none"
    summ = {"board": s0.parent.name, "run": s0.parents[2].name, "replay_deleted": deleted, "replay_rounds": rounds,
            "stripped_zone_fills": stripped, "types": dict(Counter(t for it in items for t in it["types"])),
            "types_per_item": dict(Counter("+".join(it["types"]) for it in items)),
            "origin": dict(Counter(it["origin"] for it in items)), "last_stage_with_evidence": last, "evidence": ev,
            "log": {k: (log.get(k) or {}).get("added") for k in ("stub", "stitch", "fallback")},
            "fallback_cleanup": (log.get("fallback") or {}).get("cleanup"), "informational": True}
    row = next((json.loads(x) for x in (s0.parents[1] / "results.jsonl").read_text().splitlines()
                if json.loads(x).get("board") == s0.parent.name), None)
    d = ((row or {}).get("tiers") or {}).get("detail") or {}
    summ["row_deleted"], summ["row_rounds"] = d.get("deleted_copper"), d.get("prune_rounds")
    summ["replay_matches_row"] = (summ["row_deleted"], summ["row_rounds"]) == (deleted, rounds)
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    return summ


def table(root: Path) -> None:
    rows = [json.loads(p.read_text()) for p in sorted(root.glob("*/summary.json"))]
    types = sorted({t for r in rows for t in r["types"]})
    orig = sorted({o for r in rows for o in r["origin"]})
    head = ["board", "run", "row_deleted", "row_rounds", "replay_deleted", "replay_rounds", "match"] \
        + [f"type:{t}" for t in types] + [f"origin:{o}" for o in orig]
    lines = ["\t".join(head)]
    for r in rows:
        lines.append("\t".join(map(str, [r["board"], r["run"], r["row_deleted"], r["row_rounds"], r["replay_deleted"],
                                         r["replay_rounds"], "yes" if r["replay_matches_row"] else "replay differs"]
                                + [r["types"].get(t, 0) for t in types] + [r["origin"].get(o, 0) for o in orig])))
    (root / "table.tsv").write_text("\n".join(lines) + "\n")
    print(json.dumps({"rows": len(rows), "table": str(root / "table.tsv")}))


if __name__ == "__main__":
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
    if sys.argv[1] == "--table":
        table(Path(sys.argv[2]))
    else:
        s = replay(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
        print(json.dumps({k: s[k] for k in ("board", "replay_deleted", "replay_rounds", "row_deleted", "row_rounds",
                                            "replay_matches_row", "types", "origin")}))
