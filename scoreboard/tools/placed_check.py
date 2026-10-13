"""STANDS or CHANGED per board: is a version's placed board the stored version's placed board, byte for byte?

The check of pcb-c1ii's RULING (runs/referee/pcb-c1ii/ruling.md, item (c)) with the lead's CONDITION A
(runs/lead/review-201109/note-ruling.md). It hashes files and reads NO row, tier or score, and runs no placer.

A board STANDS when all of these hold, otherwise it is CHANGED (each reason is named):
  1. the placer's status is "ok" in every pass (PASS/<id>/place_status.json, key "status");
  2. sha256 of place/placed.kicad_pcb is one value over every pass and every stored run folder;
  3. on the stored side that file is also the board folder's placed.kicad_pcb (the copy the router read), and the
     same holds for each project file there;
  4. sha256 of place/input.kicad_pcb and of place/fixed.json is one value over every pass and stored run folder;
  5. CONDITION A: for each project file beside place/placed.kicad_pcb (.kicad_pro, .kicad_dru) the sha256 is one
     value over every pass and every stored run folder; present on one side and absent on another is a difference.
Stored run folders that differ among themselves on a board make it CHANGED: it cannot equal each of them.

A missing input is an error (exit 2), never STANDS and never CHANGED: a board folder or place_status.json missing
from a pass, a pass with status "ok" and no placed board, a stored run without the board's placed board, an input
or a fixed list missing anywhere.

  uv run python scoreboard/tools/placed_check.py --manifest eval/suites/place-v2.json \
      --pass A=<dir> --pass B=<dir> --stored <run>/place-v2 --stored ... --stored ... --out <file.json> [--check]

<dir>/<board id>/place/... on both sides. Writes --out (every hash and reason) and <out stem>.changed.txt (the
changed ids, sorted, one a line) ONCE: an existing --out is never overwritten; --check builds again and compares.
Prints one JSON summary with the changed list and the sha256 of the changed file. Exit 0 = the list is written (or
--check found it equal), 1 = --check differs or --out exists, 2 = a missing input.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ME = "scoreboard/tools/placed_check.py"
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")   # eval.e2e.PROJECT_EXTS at fdd5eef (a test compares the two)
MAX_CHANGED = 9                               # the RULING's item (d): more changed boards = 3 full runs


class Stop(Exception):
    pass


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fsha(p: Path):
    return sha(p.read_bytes()) if p.is_file() else None


def changed_bytes(changed: list) -> bytes:
    return "".join(b + "\n" for b in sorted(changed)).encode()


def side_hashes(d: Path, board: str, label: str, stored: bool) -> dict:
    """The hashes of one board in one folder. Raises Stop on a missing input."""
    bd = d / board
    if not bd.is_dir():
        raise Stop(f"{label}: no folder for {board}")
    out: dict = {"label": label, "status": "stored"}
    if not stored:
        sp = bd / "place_status.json"
        if not sp.is_file():
            raise Stop(f"{label}: {board}: no place_status.json")
        out["status"] = json.loads(sp.read_text()).get("status")
    for key, name in (("input", "input.kicad_pcb"), ("fixed", "fixed.json")):
        out[key] = fsha(bd / "place" / name)
        if out[key] is None:
            raise Stop(f"{label}: {board}: no place/{name}")
    out["placed"] = fsha(bd / "place/placed.kicad_pcb")
    if out["placed"] is None and (stored or out["status"] == "ok"):
        raise Stop(f"{label}: {board}: no place/placed.kicad_pcb")
    out["project"] = {ext: fsha(bd / "place" / ("placed" + ext)) for ext in PROJECT_EXTS}
    if stored:
        out["router_copy"] = {"placed": fsha(bd / "placed.kicad_pcb"),
                              **{ext: fsha(bd / ("placed" + ext)) for ext in PROJECT_EXTS}}
        if out["router_copy"]["placed"] is None:
            raise Stop(f"{label}: {board}: no placed.kicad_pcb in the board folder (the router's copy)")
    return out


def word(sides: list) -> tuple:
    """(STANDS or CHANGED, reasons) from the hashes of one board on every side. Pure."""
    why = []
    for s in sides:
        if s["status"] not in ("ok", "stored"):
            why.append(f"placer status in {s['label']}: {s['status']}")
    for key, name in (("placed", "place/placed.kicad_pcb"), ("input", "place/input.kicad_pcb"),
                      ("fixed", "place/fixed.json")):
        vals = {s["label"]: s[key] for s in sides}
        if len(set(vals.values())) != 1:
            why.append(f"{name} differs: " + ", ".join(f"{k} {str(v)[:12]}" for k, v in vals.items()))
    for ext in PROJECT_EXTS:
        vals = {s["label"]: s["project"][ext] for s in sides}
        if len(set(vals.values())) != 1:
            why.append(f"project file place/placed{ext} differs (absent = None): "
                       + ", ".join(f"{k} {str(v)[:12]}" for k, v in vals.items()))
    for s in sides:
        rc = s.get("router_copy")
        if rc is None:
            continue
        if rc["placed"] != s["placed"]:
            why.append(f"{s['label']}: the board folder's placed.kicad_pcb is not its place/placed.kicad_pcb")
        for ext in PROJECT_EXTS:
            if rc[ext] != s["project"][ext]:
                why.append(f"{s['label']}: the board folder's project file placed{ext} is not its place/placed{ext}")
    return ("CHANGED" if why else "STANDS"), why


def build(manifest: Path, passes: list, stored: list) -> dict:
    """passes: [(label, dir)], stored: [dir]. Raises Stop on a missing input."""
    if len(passes) < 2:
        raise Stop("the check needs at least two passes")
    if not stored:
        raise Stop("the check needs at least one stored run folder")
    if len({k for k, _ in passes}) != len(passes):
        raise Stop("two passes carry one label")
    raw = manifest.read_bytes()
    ids = json.loads(raw)["ids"]
    for label, d in passes + [(f"stored {i + 1}", d) for i, d in enumerate(stored)]:
        if not Path(d).is_dir():
            raise Stop(f"{label}: no folder {d}")
    boards = {}
    for b in ids:
        sides = [side_hashes(Path(d), b, f"pass {k}", False) for k, d in passes]
        sides += [side_hashes(Path(d), b, f"stored {i + 1}", True) for i, d in enumerate(stored)]
        w, why = word(sides)
        boards[b] = {"word": w, "reasons": why, "sides": sides}
    changed = sorted(b for b, x in boards.items() if x["word"] == "CHANGED")
    return {"generated_by": ME, "manifest": str(manifest), "manifest_sha256": sha(raw), "n": len(ids),
            "passes": [{"label": k, "dir": str(d)} for k, d in passes], "stored": [str(d) for d in stored],
            "project_exts": list(PROJECT_EXTS), "stands": len(ids) - len(changed), "changed": changed,
            "changed_sha256": sha(changed_bytes(changed)), "max_changed": MAX_CHANGED,
            "composed_way": ("open" if len(changed) <= MAX_CHANGED
                             else f"dropped: {len(changed)} changed boards, more than {MAX_CHANGED} (3 full runs)"),
            "boards": boards}


def summary(rep: dict) -> dict:
    return {"n": rep["n"], "stands": rep["stands"], "n_changed": len(rep["changed"]), "changed": rep["changed"],
            "changed_sha256": rep["changed_sha256"], "composed_way": rep["composed_way"],
            "reasons": {b: rep["boards"][b]["reasons"][:3] for b in rep["changed"][:6]}}


def main(argv: list) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--pass", dest="passes", action="append", default=[], help="LABEL=DIR, at least two")
    ap.add_argument("--stored", action="append", default=[], help="a stored run's suite folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    lst = out.with_suffix(".changed.txt")
    try:
        if any("=" not in p for p in a.passes):
            raise Stop("--pass takes LABEL=DIR")
        rep = build(Path(a.manifest), [tuple(p.split("=", 1)) for p in a.passes], a.stored)
    except (Stop, FileNotFoundError, json.JSONDecodeError, KeyError) as e:
        print(json.dumps({"error": f"missing input: {e}", "written": False}))
        return 2
    text = json.dumps(rep, indent=1) + "\n"
    if a.check:
        same = out.is_file() and out.read_text() == text and lst.is_file() and lst.read_bytes() == changed_bytes(rep["changed"])
        print(json.dumps(dict(summary(rep), check="same" if same else "DIFFERS")))
        return 0 if same else 1
    if out.exists() or lst.exists():
        print(json.dumps({"error": f"{out} or {lst} exists: the list is written once (use --check)", "written": False}))
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    lst.write_bytes(changed_bytes(rep["changed"]))
    print(json.dumps(dict(summary(rep), written=[str(out), str(lst)])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
