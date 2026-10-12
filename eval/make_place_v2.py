"""Release material of the second placement suite, place-v2 (the human's letter B on
comms/rfc/2026-10-11-second-placement-suite.md). The scorer stays p1 and no file of p1 is touched (eval/PROTOCOL.md
section 11); a changed suite file is a new release.

    uv run python -m eval.make_place_v2 --measure [--cpus 8-15,24-31]   KiCad DRC and pcbnew on the pool's boards
    uv run python -m eval.make_place_v2            writes eval/suites/place-v2.json from the measure file
    uv run python -m eval.make_place_v2 --check    exit 1 when a rebuild would change the suite file (writes nothing)

Routes nothing and runs no placer. Inputs, all read only:
  data/manifests/place-v2.json and place-v2.SHA256SUMS   the pool: the builder's boards after "one board per
                                                         repository", 5 files a board, and their hashes
  data/boards/placement/<id>/                            the files (FILES)
  runs/builder/pool-v2/<id>/placed.kicad_pcb             the builder's stored placed board (its placement-v4 run;
                                                         informational): a witness of rule clause 4 only, named in
                                                         the suite file with its sha256 when it decides a board
--measure writes MEASURE (one record a board, no times in it) and keeps every KiCad DRC JSON beside it; at most 4
boards at once. The build fails closed: a board file whose sha256 is not SHA256SUMS', a measure record of other
bytes, a witness file that changed since it was measured, an id that place-v1 has, or fewer than MIN_KEPT kept
boards stops it. Prints one JSON line; the comparison with the builder's table (informational, not part of the
suite file) goes to runs/referee/place-v2-release/crosscheck.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import drc, geom, make_place_v1, metrics, placement, sexpr

ROOT = Path(__file__).resolve().parent.parent
NAME = "place-v2"
SCORER = "p1"
REQUEST = "comms/rfc/2026-10-11-second-placement-suite.md"
SUITE = ROOT / "eval" / "suites" / "place-v2.json"
V1_SUITE = ROOT / "eval" / "suites" / "place-v1.json"
MANIFEST = ROOT / "data" / "manifests" / "place-v2.json"
SUMS = ROOT / "data" / "manifests" / "place-v2.SHA256SUMS"
BOARDS = ROOT / "data" / "boards" / "placement"
FILES = make_place_v1.FILES
PIN = dict(make_place_v1.PIN)  # one pin for both placement suites (the request's part v)
BUILDER_PLACED = ROOT / "runs" / "builder" / "pool-v2"
BUILDER_TABLE = ROOT / "runs" / "builder" / "pool-v2-cands" / "table.tsv"
OUT = ROOT / "runs" / "referee" / "place-v2-release"
MEASURE = OUT / "measure.json"
DETAILS = OUT / "crosscheck.json"
WITNESSES = (("reference", "the human placement, one of the board's 5 files"),
             ("builder-placed", "the builder's stored placed board (its placement-v4 run; informational file)"))
PART_CLASSES = ("with_free", "one_part", "fixed_parts", "board")
KEPT_BY_EVERY_PLACEMENT = ("one_part", "fixed_parts", "board")
MIN_FREE = 3
MIN_KEPT = 30  # the request: "under 30 boards I stop and ask again"
JOBS = 4
CAP = placement.DRC_CAP  # kicad-cli reports at most 199 items of a type
NULL_UUID = "00000000-0000-0000-0000-000000000000"  # KiCad's "no item"
RULE = ("Rule B. A board of the pool stays when all four clauses hold. (1) outline: pcbnew builds a board area from "
        "the outline of input.kicad_pcb (eval.placement.geometry: area_ok). (2) free parts: at least 3 footprints of "
        "the input are not named in fixed.json. (3) no DRC item that every placement keeps: KiCad's DRC on "
        "input.kicad_pcb under its own rules and eval.metrics.POLICY (the policy of tier T3) has no error item of "
        "class one_part, fixed_parts or board (input_split), and no type with error items is at the report cap of "
        "199 items (a type at the cap with warnings only hides no counted item; capped_types flags it). (4) one "
        "legal placement known from files: P0 (eval.placement.check against the input) passes on "
        "reference.kicad_pcb, or, when it fails there, on the builder's stored placed board; the first file that "
        "passes is the board's witness, named with its sha256. The pool is the builder's list after 'one board per "
        "repository' (repository not in place-v1; of one repository the board with more footprints).")
SPLIT = ("input_split = the error items of clause 3's DRC by the footprints an item touches (every uuid inside a "
         "footprint counts as that footprint): with_free (a free footprint together with another footprint or with "
         "an object outside every footprint: another placement can clear it), one_part (one footprint and nothing "
         "else), fixed_parts (fixed footprints only, with or without objects outside footprints), board (no "
         "footprint: outline, zones, board graphics). keeps = one_part + fixed_parts + board: such an item does not "
         "depend on where a free part is. The null uuid (KiCad's 'no item') names no object and is left out of an "
         "item, also when a footprint of the board carries it. Excluded items and warnings are not counted. "
         "witness_keeps is the same count on the witness placement's DRC, and with_free_also_on_witness counts the "
         "input's with_free items found again there (same type, same uuids): two checks of the split, not clauses.")
FILES_NOTE = ("The 5 files of a board are byte copies of the builder's stored conversion output, copied once and "
              "pinned by sha256 (data/manifests/place-v2.SHA256SUMS), as place-v1's were. They are not a fresh run "
              "of the frozen conversion: pcbnew gives every item without an id a new random one.")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel(p: Path) -> str:
    return str(Path(p).relative_to(ROOT))


def read_sums(path: Path = SUMS) -> dict[str, dict[str, str]]:
    return make_place_v1.read_sums(path)


def owners(tree) -> tuple[dict[str, str | None], dict[str, str]]:
    """({uuid: the footprint that holds it, None for an object outside every footprint}, {footprint uuid: reference})
    of a parsed board. Every uuid at any depth inside a footprint (pads, graphics, texts, zones) maps to it."""
    own: dict[str, str | None] = {}
    refs: dict[str, str] = {}

    def walk(node, fp: str) -> None:
        for k in node:
            if isinstance(k, list):
                u = geom.uuid_of(k)
                if u is not None:
                    own[u] = fp
                walk(k, fp)

    for c in tree:
        if not isinstance(c, list):
            continue
        u = geom.uuid_of(c)
        if sexpr.head(c) == "footprint":
            if u is not None:
                refs[u] = geom.ref_of(c)
                own[u] = u
                walk(c, u)
        elif u is not None:
            own[u] = None
    return own, refs


def classify(report: dict, own: dict, free: set[str]) -> list[tuple[str, str, tuple[str, ...]]]:
    """(type, class, the item's uuids sorted) of every counted item of one KiCad DRC report (SPLIT);
    own = owners(board)[0], free = the uuids of the free footprints."""
    out = []
    for v in report.get("violations") or []:
        if v.get("severity") != "error" or v.get("excluded"):
            continue
        uu = [str(i.get("uuid")) for i in v.get("items") or []]
        owner = [own.get(u) for u in uu if u != NULL_UUID]
        fps = {o for o in owner if o is not None}
        rest = sum(o is None for o in owner)
        if fps & free and (len(fps) > 1 or rest):
            cls = "with_free"
        elif not fps:
            cls = "board"
        elif len(fps) == 1 and not rest:
            cls = "one_part"
        else:
            cls = "fixed_parts"
        out.append((str(v.get("type", "?")), cls, tuple(sorted(uu))))
    return out


def split(report: dict, own: dict, free: set[str]) -> dict:
    """SPLIT of one KiCad DRC report, counted."""
    items = classify(report, own, free)
    kinds = Counter(t for t, _, _ in items)
    parts = Counter(c for _, c, _ in items)
    keeps = Counter(t for t, c, _ in items if c in KEPT_BY_EVERY_PLACEMENT)
    by_type = Counter(str(v.get("type", "?")) for v in report.get("violations") or [])
    capped = sorted(t for t, n in by_type.items() if n >= CAP)
    return {"n": len(items), "kinds": dict(sorted(kinds.items())),
            "parts": {k: parts.get(k, 0) for k in PART_CLASSES}, "keeps": sum(keeps.values()),
            "keeps_kinds": dict(sorted(keeps.items())),
            "unmapped_uuids": sum(u != NULL_UUID and u not in own for _, _, uu in items for u in uu),
            "null_uuids": sum(u == NULL_UUID for _, _, uu in items for u in uu),
            "capped_types": capped, "capped_error_types": [t for t in capped if kinds.get(t)]}


def witness_files(bid: str) -> list[tuple[str, Path]]:
    return [("reference", BOARDS / bid / "reference.kicad_pcb"), ("builder-placed", BUILDER_PLACED / bid / "placed.kicad_pcb")]


def measure_board(bid: str, out: Path = OUT) -> dict:
    """One board's record: the facts the four clauses read. KiCad DRC and pcbnew only."""
    d, keep = BOARDS / bid, out / "drc" / bid
    keep.mkdir(parents=True, exist_ok=True)
    inp = d / "input.kicad_pcb"
    own, refs = owners(sexpr.parse_file(inp))
    free = {u for u in refs if u not in placement.load_fixed(d / "fixed.json")}
    rec: dict = {"id": bid, "sha256": {f: sha((d / f).read_bytes()) for f in FILES}, "footprints": len(refs),
                 "free": len(free), "fixed": len(refs) - len(free)}
    with tempfile.TemporaryDirectory(prefix="pv2-", dir=keep) as td:
        try:
            rec["outline"] = {"area_ok": bool(placement.geometry(inp, free, Path(td))["area_ok"])}
        except placement.PlacementError as e:
            rec["outline"] = {"area_ok": False, "error": str(e)[:200]}
        r = drc.run(inp, severity_overrides=metrics.POLICY, keep_json=keep / "input_drc.json", return_report=True)
        rec["kicad_version"] = r.get("kicad_version")
        rec["input_split"] = split(r["report"], own, free)
        movable = [(t, uu) for t, cls, uu in classify(r["report"], own, free) if cls == "with_free"]
        rec["tried"], rec["witness"], rec["witness_keeps"] = [], None, None
        for kind, path in witness_files(bid):
            if not path.is_file():
                rec["tried"].append({"kind": kind, "file": rel(path), "sha256": None, "P0_ok": False,
                                     "reasons": ["no such file"]})
                continue
            p0 = placement.check(inp, path, d / "fixed.json", workdir=Path(td), keep_drc_json=keep / f"p0_{kind}.json")
            t = {"kind": kind, "file": rel(path), "sha256": sha(path.read_bytes()), "P0_ok": bool(p0["P0_ok"]),
                 "reasons": [str(x)[:160] for x in p0["reasons"][:3]], "n_reasons": len(p0["reasons"])}
            rec["tried"].append(t)
            if t["P0_ok"]:
                rec["witness"] = {k: t[k] for k in ("kind", "file", "sha256")}
                rw = drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY,
                             keep_json=keep / "witness_drc.json", return_report=True)
                wown = owners(sexpr.parse_file(path))[0]
                s = split(rw["report"], wown, free)
                there = {(t, uu) for t, _, uu in classify(rw["report"], wown, free)}
                rec["witness_keeps"] = {"keeps": s["keeps"], "keeps_kinds": s["keeps_kinds"],
                                        "capped_types": s["capped_types"],
                                        "with_free_also_on_witness": sum(m in there for m in movable)}
                break
    return rec


def measure(cpus: list[int] | None = None, jobs: int = JOBS, out: Path = OUT) -> dict:
    if cpus and hasattr(os, "sched_setaffinity"):
        os.sched_setaffinity(0, set(cpus))  # the KiCad subprocesses inherit it
    ids = json.loads(MANIFEST.read_text())["ids"]
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=min(jobs, JOBS)) as ex:
        recs = list(ex.map(lambda b: measure_board(b, out), ids))
    doc = {"suite": NAME, "policy": dict(sorted(metrics.POLICY.items())), "evaluator": metrics.EVALUATOR,
           "kicad_version": sorted({str(r.get("kicad_version")) for r in recs}), "boards": recs}
    (out / "measure.json").write_text(json.dumps(doc, indent=1) + "\n")
    return doc


def reasons(rec: dict) -> list[str]:
    """Why a measured board is not kept; empty when all four clauses of RULE hold."""
    out = []
    s = rec["input_split"]
    if not rec["outline"]["area_ok"]:
        out.append("clause 1: the input's outline gives no board area")
    if rec["free"] < MIN_FREE:
        out.append(f"clause 2: {rec['free']} free parts (under {MIN_FREE})")
    if s["keeps"]:
        out.append(f"clause 3: {s['keeps']} DRC items that every placement keeps " + json.dumps(s["keeps_kinds"]))
    elif s["capped_error_types"]:
        out.append(f"clause 3: the input's DRC report is at the cap for {s['capped_error_types']}, a type with "
                   "error items (cannot be decided)")
    if rec["witness"] is None:
        out.append("clause 4: P0 fails on " + " and on ".join(t["kind"] for t in rec["tried"]))
    return out


def _builder_table() -> dict | None:
    if not BUILDER_TABLE.is_file():
        return None
    with open(BUILDER_TABLE, newline="") as f:
        return {r["board"]: r for r in csv.DictReader(f, delimiter="\t")}


def build() -> tuple[dict, list[dict]]:
    """(the suite file's content, per-board details for the cross-check file)."""
    man = json.loads(MANIFEST.read_text())
    sums = read_sums()
    doc = json.loads(MEASURE.read_text())
    recs = {r["id"]: r for r in doc["boards"]}
    if sorted(recs) != sorted(man["ids"]) or sorted(sums) != sorted(man["ids"]) or len(set(man["ids"])) != len(man["ids"]):
        raise ValueError("the manifest, SHA256SUMS and the measure file do not name the same boards")
    v1 = json.loads(V1_SUITE.read_text())
    shared = sorted(set(man["ids"]) & (set(v1["ids"]) | {d["id"] for d in v1["dropped"]}))
    if shared:
        raise ValueError(f"boards of place-v1 in the pool of {NAME}: {shared[:5]}")
    if doc["policy"] != dict(sorted(metrics.POLICY.items())):
        raise ValueError("the measure file was made under another DRC policy than eval.metrics.POLICY")
    info = {b["id"]: b for b in man["boards"]}
    table = _builder_table()
    boards, dropped, details = [], [], []
    for bid in man["ids"]:
        d, rec = BOARDS / bid, recs[bid]
        hashes = {f: sums[bid][f] for f in FILES}
        wrong = [f for f in FILES if not (d / f).is_file() or sha((d / f).read_bytes()) != hashes[f]]
        if wrong or rec["sha256"] != hashes:
            raise ValueError(f"{bid}: board files {wrong} or the measured files are not SHA256SUMS'")
        w = rec["witness"]
        if w is not None and (not (ROOT / w["file"]).is_file() or sha((ROOT / w["file"]).read_bytes()) != w["sha256"]):
            raise ValueError(f"{bid}: the witness file {w['file']} is not the measured one")
        why = reasons(rec)
        b = info[bid]
        out = {"id": bid, "repository": b.get("repository"), "footprints": rec["footprints"], "free": rec["free"],
               "fixed": rec["fixed"], "copper_layers": b.get("copper_layers"), "sha256": hashes,
               "outline_closes": rec["outline"]["area_ok"],
               "input_split": {k: rec["input_split"][k] for k in ("n", "kinds", "parts", "keeps", "keeps_kinds",
                                                                  "capped_types")},
               "witness": w, "witness_keeps": (rec["witness_keeps"] or {}).get("keeps"),
               "with_free_also_on_witness": (rec["witness_keeps"] or {}).get("with_free_also_on_witness")}
        if why:
            dropped.append({**out, "reason": "; ".join(why),
                            "tried": [{k: t[k] for k in ("kind", "file", "sha256", "P0_ok", "reasons")}
                                      for t in rec["tried"]]})
        else:
            boards.append(out)
        row = (table or {}).get(bid)
        details.append({"board": bid, "kept": not why, "reasons": why, "witness": w and w["kind"],
                        "tried": [(t["kind"], t["P0_ok"]) for t in rec["tried"]],
                        "input_split": rec["input_split"], "witness_keeps": rec["witness_keeps"],
                        "counts_mine": [rec["footprints"], rec["free"], rec["fixed"]],
                        "counts_builder": [b.get("footprints"), b.get("free"), b.get("fixed")],
                        "builder": None if row is None else {k: row.get(k) for k in (
                            "ref_p0", "intrinsic_items", "placement_items", "placement_types", "legal_known",
                            "outline_closed", "rule_B", "kept_B", "split_source")}})
    if len(boards) < MIN_KEPT:
        raise ValueError(f"{len(boards)} boards kept, under {MIN_KEPT}: the Referee stops and asks again ({REQUEST})")
    suite = {
        "name": NAME,
        "kind": "placement suite (docs/PCB_END_TO_END.md section 4); built by eval/make_place_v2.py",
        "request": REQUEST,
        "scorer": SCORER,
        "boards_root": rel(BOARDS),
        "files": list(FILES),
        "files_note": FILES_NOTE,
        "source_manifest": {"path": rel(MANIFEST), "sha256": sha(MANIFEST.read_bytes())},
        "hashes": {"path": rel(SUMS), "sha256": sha(SUMS.read_bytes())},
        "inner_router": dict(PIN),
        "rule": RULE,
        "input_split": SPLIT,
        "witness_kinds": {k: v for k, v in WITNESSES},
        "measure": {"path": rel(MEASURE), "sha256": sha(MEASURE.read_bytes()), "evaluator": doc["evaluator"],
                    "kicad_version": doc["kicad_version"], "policy": doc["policy"]},
        "pool": len(man["ids"]),
        "ids": [b["id"] for b in boards],
        "dropped": dropped,
        "boards": boards,
    }
    return suite, details


def summary(suite: dict, details: list[dict]) -> dict:
    kept = [d for d in details if d["kept"]]
    out = {"suite": NAME, "pool": suite["pool"], "kept": len(suite["ids"]),
           "dropped": {d["id"]: d["reason"][:90] for d in suite["dropped"]},
           "witness": dict(Counter(d["witness"] for d in kept)), "files_ok": len(details) * len(FILES),
           "with_free_items_in_inputs": sum(d["input_split"]["parts"]["with_free"] for d in details),
           "unmapped_uuids": sum(d["input_split"]["unmapped_uuids"] for d in details),
           "null_uuids": {d["board"]: d["input_split"]["null_uuids"] for d in details if d["input_split"]["null_uuids"]},
           "capped_warning_only": sorted(d["board"] for d in details if d["input_split"]["capped_types"]
                                         and not d["input_split"]["capped_error_types"]),
           "with_free_also_on_witness": {d["board"]: d["witness_keeps"]["with_free_also_on_witness"] for d in details
                                         if d["witness_keeps"] and d["witness_keeps"]["with_free_also_on_witness"]},
           "witness_keeps_not_input_s": sorted(d["board"] for d in details if d["witness_keeps"] is not None
                                               and d["witness_keeps"]["keeps_kinds"] != d["input_split"]["keeps_kinds"]),
           "counts_not_builder_s": sorted(d["board"] for d in details if d["counts_mine"] != d["counts_builder"])}
    if all(d["builder"] is not None for d in details):
        out["builder_rule_B_not_kept"] = sorted(d["board"] for d in details if not d["kept"])
        out["reference_p0_not_builder_s"] = sorted(
            d["board"] for d in details if dict(d["tried"]).get("reference") != (d["builder"]["ref_p0"] == "yes"))
        out["keeps_not_builder_s_intrinsic"] = sorted(
            d["board"] for d in details if str(d["input_split"]["keeps"]) != str(d["builder"]["intrinsic_items"]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the release material of place-v2 (routes nothing).")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 when a rebuild would change the file")
    ap.add_argument("--measure", action="store_true", help="run KiCad DRC and pcbnew on the pool, write the measure file")
    ap.add_argument("--cpus", help="CPUs for --measure, e.g. 8-15,24-31")
    a = ap.parse_args(argv)
    if a.measure:
        from .place_suite import parse_cpus

        doc = measure(parse_cpus(a.cpus) if a.cpus else None)
        print(json.dumps({"measured": len(doc["boards"]), "measure": rel(MEASURE),
                          "sha256": sha(MEASURE.read_bytes()), "kicad_version": doc["kicad_version"]}))
        return 0
    suite, details = build()
    text = (json.dumps(suite, indent=1) + "\n").encode()
    changed = [rel(SUITE)] if not SUITE.is_file() or SUITE.read_bytes() != text else []
    if not a.check:
        SUITE.write_bytes(text)
        DETAILS.parent.mkdir(parents=True, exist_ok=True)
        DETAILS.write_text(json.dumps(details, indent=1))
    print(json.dumps({**summary(suite, details), "suite_sha256": sha(text), "check": a.check, "changed": changed}))
    return 1 if a.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
