"""Table 2 for pcb-2zca: rebuild the board the pin had just before its first legalize pass and run the same DRC.

Rebuild = fr-work/input.kicad_pcb as board, import-ses of fr-work/board.ses (kicad_py, as router.fr_keepout does),
then eval.drc.run(rules_from=input, severity_overrides=metrics.POLICY) exactly as legalize.legalize pass 1.
Witness: errors == router.log legalize.history[0].errors. No routing, no Freerouting.
Usage: fr_illegal_table2.py [board ...]   (default: all boards of both sides with err0 > 0)
Writes runs/builder/fr-illegal/table2.tsv (appends per board via full rewrite), witness.json. Informational.
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics  # noqa: E402

SIDES = {
    "H": ROOT / "runs/eval/place-v1-reference-v21-e6/place-v1",
    "P": ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1",
}
OUT = ROOT / "runs/builder/fr-illegal"
WORK = OUT / "work"
CONFLICT = {"shorting_items", "tracks_crossing", "clearance", "hole_clearance", "copper_edge_clearance",
            "track_dangling", "via_dangling"}


def parse_item(it):
    d = it.get("description") or ""
    pos = it.get("pos") or {}
    net = re.search(r"\[([^\]]*)\]", d)
    lay = re.search(r"on ([FB]\.Cu|In\d+\.Cu)", d) or re.search(r"\b([FB]\.Cu|In\d+\.Cu)\b", d)
    low = d.lower()
    kind = "other"
    for k, key in (("pad", "pad "), ("via", "via"), ("track", "track"), ("zone", "zone"), ("edge", "edge cut"),
                   ("hole", "hole")):
        if low.startswith(key) or (k == "pad" and low.startswith("pth") or low.startswith("npth")):
            kind = "pad" if k == "pad" or low.startswith(("pth", "npth")) else k
            break
    pad = re.match(r"(?:PTH |SMD |NPTH )?[Pp]ad (\S+)(?: \[[^\]]*\])? of (\S+)", d)
    return {"kind": kind, "net": net.group(1) if net else "", "layer": lay.group(1) if lay else "",
            "ref": pad.group(2) if pad else "", "pad": pad.group(1) if pad else "",
            "x": round(pos.get("x", 0), 3), "y": round(pos.get("y", 0), 3), "desc": d}


def rebuild(side, board):
    src = SIDES[side] / board / "fr-work"
    w = WORK / side / board
    if w.exists():
        shutil.rmtree(w)
    w.mkdir(parents=True)
    inp = w / "input.kicad_pcb"
    shutil.copyfile(src / "input.kicad_pcb", inp)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (src / f"input{ext}").exists():
            shutil.copyfile(src / f"input{ext}", w / f"input{ext}")
    b = w / "board.kicad_pcb"
    shutil.copyfile(src / "input.kicad_pcb", b)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (src / f"input{ext}").exists():
            shutil.copyfile(src / f"input{ext}", b.with_suffix(ext))
    out = w / "out.kicad_pcb"
    kicad_py.run("import-ses", b, src / "board.ses", out)
    r = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    return r


def main():
    summ = json.loads((OUT / "summary.json").read_text())
    want = sys.argv[1:]
    todo = []
    for side, key in (("H", "err0_gt0_H"), ("P", "err0_gt0_P")):
        for b in summ[key]:
            if not want or b in want:
                todo.append((side, b))
    tpath, wpath = OUT / "table2.jsonl", OUT / "witness.json"
    done = {}
    if wpath.exists():
        done = json.loads(wpath.read_text())
    rows = []
    if tpath.exists():
        rows = [json.loads(x) for x in tpath.read_text().splitlines() if x]
    for side, b in todo:
        key = f"{side}|{b}"
        log = [x for x in (SIDES[side] / b / "router.log").read_text().splitlines() if x.startswith("{")]
        expect = json.loads(log[-1])["legalize"]["history"][0]["errors"]
        try:
            r = rebuild(side, b)
        except Exception as e:  # noqa: BLE001
            done[key] = {"expect": expect, "got": None, "error": str(e)[:200], "witness": "no-witness"}
            continue
        rep = r["report"]
        errs = [v for v in rep.get("violations") or [] if v.get("severity") == "error" and not drc._is_excluded(v)]
        ok = r["errors"] == expect
        done[key] = {"expect": expect, "got": r["errors"], "n_error_violations": len(errs),
                     "witness": "ok" if ok else "no-witness"}
        rows = [x for x in rows if (x["side"], x["board"]) != (side, b)]
        for v in rep.get("violations") or []:
            if v.get("severity") != "error" or drc._is_excluded(v):
                continue
            its = [parse_item(i) for i in (v.get("items") or [])] + [None, None]
            rows.append({"board": b, "side": side, "witness": done[key]["witness"], "type": v.get("type"),
                         "severity": v.get("severity"), "vdesc": v.get("description"),
                         "conflict": v.get("type") in CONFLICT, "A": its[0], "B": its[1]})
    tpath.write_text("".join(json.dumps(x) + "\n" for x in rows))
    wpath.write_text(json.dumps(done, indent=1))
    bad = {k: v for k, v in done.items() if v["witness"] != "ok"}
    print(json.dumps({"checked": len(todo), "ok": len(todo) - len(bad), "no_witness": bad}))


main()
