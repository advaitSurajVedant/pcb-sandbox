"""pcb-uub7 [measure]: which router stage leaves the OPEN pool boards open (stored files only, no routing).

usage: python3 scripts/pool_open_stage.py [--recount]   prints one JSON summary; files under runs/builder/pool-open-stage/.
Informational: one or two stored runs per board, no bar, no floor, no line.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
B = R / "runs/builder"
OUT = B / "pool-open-stage"
PIN_COMMIT = "f5d8428"
BUDGET_WALL_S = 250.0
STAGES = ["NOT READ", "BUDGET", "FR-STOP", "DELETED", "OTHER"]
SETS = [  # (set, route a folder, route b folder)
    ("pool31", B / "pool-v2-route", B / "pool-v2-route-b"),
    ("b6", B / "pool-v2-b6/v4", B / "pool-v2-b6/v4b"),
]
COLS = ["board", "set", "route", "connections", "open", "wall_s", "fr_stop", "fr_unconnected", "deleted_items",
        "fallback_tried", "fallback_added", "final_open", "stage", "note"]
BCOLS = ["board", "set", "open_a", "open_b", "stage_a", "stage_b", "screen_router", "screen", "screen_wall_s",
         "reading", "budget_both"]

RE_OWN = re.compile(r"has not improved by more than|best score .* since pass", re.I)
RE_LIMIT = re.compile(r"Auto-routing stage completed with timeout")


def fr_stop(text):
    """LIMIT (the stage ended by the time limit), OWN (Freerouting's own 'has not improved' stop), else NONE."""
    if text is None:
        return None
    if RE_LIMIT.search(text):
        return "LIMIT"
    if RE_OWN.search(text):
        return "OWN"
    return "NONE"


def final_open(info):
    """The router's own last unconnected count: the last stage of __main__.py order that stored one.
    fallback.after / reroute.after are gate_score tuples (shorts, unconnected, errors); stitch/stub after are ints."""
    fb = info.get("fallback")
    if isinstance(fb, dict) and isinstance(fb.get("after"), (list, tuple)):
        return int(fb["after"][1]), "fallback.after"
    for k in ("stitch", "stub"):
        s = info.get(k)
        if isinstance(s, dict) and isinstance(s.get("after"), int):
            return s["after"], k + ".after"
    rr = info.get("reroute")
    if isinstance(rr, dict) and isinstance(rr.get("after"), (list, tuple)):
        return int(rr["after"][1]), "reroute.after"
    return None, ""


def deleted_items(info):
    """Copper items (tracks, vias: uuids) removed after Freerouting by legalize + starved (+ legalize2). Not connections."""
    n = 0
    for k in ("legalize", "starved", "legalize2"):
        v = info.get(k)
        if isinstance(v, dict) and isinstance(v.get("deleted"), int):
            n += v["deleted"]
    return n


def classify(rec):
    """rec keys: open, wall_s, fr_stop, fr_unconnected (None = missing). Returns (stage, note). Decided in order."""
    miss = [k for k in ("open", "wall_s", "fr_stop", "fr_unconnected") if rec.get(k) is None]
    if miss:
        return "NOT READ", "missing " + ",".join(miss)
    if rec["fr_stop"] == "LIMIT" or rec["wall_s"] >= BUDGET_WALL_S:
        return "BUDGET", "deleted_items=%s" % rec.get("deleted_items", 0)
    if rec["fr_stop"] == "OWN" and rec["fr_unconnected"] > 0:
        return "FR-STOP", ""
    if rec["fr_unconnected"] < rec["open"]:
        return "DELETED", "fr_unconnected=0" if rec["fr_unconnected"] == 0 else "fr count is Freerouting's own unit"
    return "OTHER", "fr_unconnected=%s open=%s" % (rec["fr_unconnected"], rec["open"])


def read_run(d):
    """One stored run folder -> record dict (None fields where a file or key is missing)."""
    rec: dict = {"open": None, "connections": None, "wall_s": None, "fr_stop": None, "fr_unconnected": None,
           "deleted_items": None, "fallback_tried": None, "fallback_added": None, "final_open": None}
    rj, wj = d / "row.json", d / "wd/row.json"
    if rj.exists():
        rec["wall_s"] = json.load(open(rj)).get("wall_s")
    if wj.exists():
        det = json.load(open(wj)).get("tiers", {}).get("detail", {})
        rec["open"], rec["connections"] = det.get("unconnected_legal"), det.get("required")
    lg = d / "wd/router.log"
    info = None
    if lg.exists() and lg.stat().st_size:
        try:
            info = json.loads(lg.read_text().strip().split("\n")[0])
        except ValueError:
            info = None
    if info:
        rec["deleted_items"] = deleted_items(info)
        ff = info.get("fr_final")
        if isinstance(ff, dict):
            rec["fr_unconnected"] = ff.get("unrouted")
        fb = info.get("fallback")
        if isinstance(fb, dict):
            rec["fallback_tried"], rec["fallback_added"] = fb.get("tried"), fb.get("added")
        rec["final_open"] = final_open(info)[0]
    fl = d / "wd/fr-work/freerouting.log"
    if fl.exists():
        rec["fr_stop"] = fr_stop(fl.read_text(errors="replace"))
    return rec


def reading(open_a, open_b, screen, is_pin):
    if not is_pin:
        return "UNSEPARATED"
    if open_a > 0 and open_b > 0:
        if screen == "INCOMPLETE":
            return "ROUTER-BOUND"
        if screen == "COMPLETE":
            return "PLACEMENT-BOUND"
    return "UNSEPARATED"


def screen_records():
    pl = B / "pl"
    rows = {}
    for f in ("route.jsonl", "reserve_route.jsonl"):
        for ln in open(pl / f):
            if ln.strip():
                r = json.loads(ln)
                rows[r["board"]] = r
    man = json.load(open(R / "data/manifests/place-v1.json"))["screening_router"]
    return rows, man


def build():
    scr, man = screen_records()
    is_pin = str(man.get("commit", "")).startswith(PIN_COMMIT)
    rows, brows = [], []
    for sname, da, db in SETS:
        names = sorted(p.name for p in da.iterdir() if p.is_dir() and (p / "row.json").exists())
        for b in names:
            recs = {}
            for rt, d in (("a", da), ("b", db)):
                recs[rt] = read_run(d / b) if (d / b).is_dir() else read_run(d / "_none_")
            if not any((r["open"] or 0) > 0 for r in recs.values()):
                continue
            st = {}
            for rt in ("a", "b"):
                r = recs[rt]
                if r["open"] == 0:
                    stage, note = "NOT OPEN", "complete in this route"
                else:
                    stage, note = classify(r)
                st[rt] = stage
                rows.append({"board": b, "set": sname, "route": rt, "connections": r["connections"], "open": r["open"],
                             "wall_s": r["wall_s"], "fr_stop": r["fr_stop"], "fr_unconnected": r["fr_unconnected"],
                             "deleted_items": r["deleted_items"], "fallback_tried": r["fallback_tried"],
                             "fallback_added": r["fallback_added"], "final_open": r["final_open"],
                             "stage": stage, "note": note})
            s = scr.get(b)
            sc = "NO RECORD" if s is None else ("COMPLETE" if s["T2"] == 1.0 else "INCOMPLETE")
            oa, ob = recs["a"]["open"] or 0, recs["b"]["open"] or 0
            rd = reading(oa, ob, sc, is_pin)
            brows.append({"board": b, "set": sname, "open_a": oa, "open_b": ob, "stage_a": st["a"], "stage_b": st["b"],
                          "screen_router": "%s %s" % (man.get("name"), man.get("commit")), "screen": sc,
                          "screen_wall_s": s["wall_s"] if s else "", "reading": rd,
                          "budget_both": st["a"] == "BUDGET" and st["b"] == "BUDGET"})
    return rows, brows, man, is_pin


def write_tsv(path, cols, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow(["" if r[c] is None else r[c] for c in cols])


def read_tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def recount(rows, brows):
    """Counts from the two tsv files as read back (strings)."""
    per_route = {rt: Counter(r["stage"] for r in rows if r["route"] == rt) for rt in ("a", "b")}
    read = Counter(b["reading"] for b in brows)
    both = Counter(b["reading"] for b in brows if str(b["budget_both"]) == "True")
    differ = [b["board"] for b in brows if b["stage_a"] != b["stage_b"]]
    return {"boards": len(brows), "rows": len(rows), "stage_route_a": dict(per_route["a"]),
            "stage_route_b": dict(per_route["b"]), "reading": dict(read), "budget_both_by_reading": dict(both),
            "stage_differs": differ}


def readme(c, man, is_pin, nunsep):
    stages = ", ".join("%s %d/%d" % (s, c["stage_route_a"].get(s, 0), c["stage_route_b"].get(s, 0))
                       for s in STAGES + ["NOT OPEN"])
    minutes = round(nunsep * 270 / 4 / 60)
    L = [
        "pcb-uub7 [measure], informational: stored files only, no routing, no line, no bar; 1-2 stored runs per board.",
        "ITEM 0 (column <- file: key; router.log is one JSON line written by router/fr_keepout/__main__.py):",
        "  open, connections <- wd/row.json tiers.detail.unconnected_legal / .required (eval/metrics.py:386-394; T2=1-open/required).",
        "  wall_s <- row.json wall_s. fr_unconnected <- router.log fr_final.unrouted (__main__.py:85-88: last 'final score: S (N unrouted'",
        "    line of fr-work/freerouting.log, regex base._SCORE in eval/baselines/freerouting.py:45; the unit is Freerouting's own, not in the repo).",
        "  fr_stop <- fr-work/freerouting.log: OWN 'has not improved by more than', LIMIT 'completed with timeout', else NONE.",
        "  deleted_items <- legalize.deleted + starved.deleted (+legalize2): legalize.py:61-79, COPPER ITEMS (uuids), not connections.",
        "  fallback_tried/added <- fallback.tried/added (fallback.py:251,257): connection pairs of kept batches; the cleanup may delete them.",
        "  final_open <- last of fallback.after[1] / stitch.after / stub.after / reroute.after[1] (gate_score = shorts, unconnected, errors):",
        "    KiCad DRC unconnected count (reroute.py:46), not the scorer's pruned count; stage rule is in classify() of the script.",
        "STAGE per route (BUDGET/FR-STOP/DELETED/OTHER/NOT READ; NOT OPEN = complete in that route), route a/b: " + stages,
        "PART B first line: screen is %s (manifest place-v1.json screening_router: %s %s, 300 s; pin = fr-keepout-v21 f5d8428)." % (
            "the pin" if is_pin else "not the pin", man.get("name"), man.get("commit")),
        "  Screen records: runs/builder/pl/route.jsonl + reserve_route.jsonl (T2 of the human placement; COMPLETE = T2 1.0).",
        "READING (boards %d): %s" % (c["boards"], json.dumps(c["reading"], sort_keys=True)),
        "  BUDGET in both routes, per reading: %s" % json.dumps(c["budget_both_by_reading"], sort_keys=True),
        "Boards whose routes a and b differ in stage (%d): %s" % (len(c["stage_differs"]), ", ".join(c["stage_differs"]) or "none"),
        "NOT measured: whether another router completes these boards; the human placement under the pin (screen was v19); the time",
        "  of each stage; what a deleted item was worth in connections; one run per side, so a vs b spread is only a hint.",
        "A routed human-placement side (needed, all %d UNSEPARATED boards; the lead decides): eval.e2e of each board's" % nunsep,
        "  runs/builder/pl/<board>/reference.kicad_pcb as the placed board, pinned router, taskset 8-15,24-31, 4 at a time:",
        "  about %d boards x 270 s / 4 = %d min (only boards whose reference passes P0 are meaningful; see pool-v2 ref_p0)." % (nunsep, minutes),
        "Files: table.tsv (part A), boards.tsv (part B + reading), summary.json. Script: scripts/pool_open_stage.py.",
    ]
    return L


def main():
    rows, brows, man, is_pin = build()
    OUT.mkdir(parents=True, exist_ok=True)
    write_tsv(OUT / "table.tsv", COLS, rows)
    write_tsv(OUT / "boards.tsv", BCOLS, brows)
    c = recount(read_tsv(OUT / "table.tsv"), read_tsv(OUT / "boards.tsv"))
    nunsep = c["reading"].get("UNSEPARATED", 0)
    (OUT / "README.md").write_text("\n".join(readme(c, man, is_pin, nunsep)) + "\n")
    c["screen_is_pin"] = is_pin
    json.dump(c, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps(c))


if __name__ == "__main__":
    main()
