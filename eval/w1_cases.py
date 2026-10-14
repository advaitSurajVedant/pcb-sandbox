"""Track-width release e8 (rule 4C): build the boards of a w1 suite under runs/, the old case plus the w1 files.

A w1 suite (eval/suites/w1/<suite>/<suite>.json) lists per board the sha256 of every file of its case: the old
suite's files byte for byte, input.kicad_pro rewritten by eval.widths.generate on the boards whose rules the
designer's widths change (the w1 folder holds that file), and input.necks.json (every board; the neck check 3C
reads it beside the scored input, eval.widths.neck_exempt). Budget, ids and free stay in the old manifest
(successor_of), whose sha256 the w1 manifest names: it is checked before anything is read, and the w1 manifests are
never edited (REVIEW c20261014-135129 R12 (a)).

cases(w1, dest)            dev suites (eval.run_suite): eval.suites.build.materialize of the old suite (hash-
                           checked; build.make_case is never pointed at a w1 folder), each case copied to
                           dest/<id>/, the w1 files put over it, then every listed file checked by sha256.
place_view(w1, old, dest)  placement suites (eval.place_suite): the same from the old board folders; returns the
                           manifest place_suite reads (ids and free from the old one, boards[].sha256 from w1's).
Any mismatch, a board missing on either side or a board without its neck file raises W1Error: a w1 board is never
scored without its rule file or with the neck check off. A destination under eval/suites/ is refused.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from eval.suites import build

ROOT = build.ROOT
SUITES = (ROOT / "eval" / "suites").resolve()
W1 = SUITES / "w1"
NECKS = "input.necks.json"
OVERLAY = ("input.kicad_pro", NECKS)  # the only files a w1 folder holds beside its manifest


class W1Error(RuntimeError):
    pass


def resolve(name) -> str:
    """The manifest path of a w1 suite given by its bare name (dev-v2-w1); any other name unchanged."""
    p = W1 / str(name) / f"{name}.json"
    return str(p) if not str(name).endswith(".json") and p.is_file() else str(name)


def is_w1(man: dict) -> bool:
    return "successor_of" in man


def load(path) -> tuple[dict, dict, Path]:
    """(w1 manifest, old manifest, w1 folder). The old manifest must have the sha256 the w1 one names, both must
    hold the same boards, and every w1 board must list its neck file."""
    p = Path(path)
    w1 = json.loads(p.read_text())
    s = w1.get("successor_of") or {}
    old_p = ROOT / str(s.get("manifest", ""))
    if not s.get("manifest") or not old_p.is_file() or build.sha256(old_p) != s.get("sha256"):
        raise W1Error(f"{w1.get('suite')}: old manifest {s.get('manifest')} missing or not sha256 {s.get('sha256')}")
    old = json.loads(old_p.read_text())
    old_ids = old["ids"] if "ids" in old else [b["id"] for b in old["boards"]]
    ids = [b["id"] for b in w1["boards"]]
    if sorted(old_ids) != sorted(ids) or len(set(ids)) != len(ids):
        raise W1Error(f"{w1.get('suite')}: boards differ from {s.get('suite')}: "
                      f"{sorted(set(old_ids) ^ set(ids))[:5]}")
    no_necks = [b["id"] for b in w1["boards"] if NECKS not in b.get("sha256", {})]
    if no_necks:
        raise W1Error(f"{w1.get('suite')}: no {NECKS} listed for {no_necks[:5]}")
    return w1, old, p.parent


def _dest(dest) -> Path:
    d = Path(dest).resolve()
    if d == SUITES or SUITES in d.parents:
        raise W1Error(f"refused: {dest} is under eval/suites/ (w1 boards are built under runs/)")
    return d


def overlay(board: dict, w1_dir: Path, case_dir: Path) -> None:
    """Put the board's w1 files over its copied old case, each only after its sha256 is the listed one; then
    every file the w1 manifest lists for the board must be in case_dir with its sha256."""
    want = board["sha256"]
    for name in OVERLAY:
        f = Path(w1_dir) / board["id"] / name
        if f.is_file():
            if build.sha256(f) != want.get(name):
                raise W1Error(f"{board['id']}/{name}: not the sha256 the w1 manifest lists")
            shutil.copyfile(f, case_dir / name)
    bad = sorted(n for n, h in want.items() if not (case_dir / n).is_file() or build.sha256(case_dir / n) != h)
    if bad:
        raise W1Error(f"{board['id']}: missing or sha256 mismatch for {bad}")


def _fresh_copy(src: Path, d: Path) -> None:
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(src, d)


def cases(path, dest=None, old_root=None) -> list[dict]:
    """The cases of a w1 dev suite, as build.materialize returns them, with input and reference under dest."""
    w1, _old, w1_dir = load(path)
    root = _dest(dest if dest else build.OUT / w1["suite"])
    old_cases = {c["id"]: c for c in build.materialize(str(ROOT / w1["successor_of"]["manifest"]), old_root)}
    out = []
    for b in w1["boards"]:
        c = old_cases[b["id"]]
        d = root / b["id"]
        _fresh_copy(Path(c["input"]).parent, d)
        overlay(b, w1_dir, d)
        out.append({**c, "input": str(d / "input.kicad_pcb"),
                    "reference": str(d / "reference.kicad_pcb") if c.get("reference") else None, "w1": True})
    return out


def place_view(path, old_root, dest=None) -> tuple[dict, Path]:
    """(manifest for eval.place_suite.run, boards root) of a w1 placement suite; the boards are built under dest."""
    w1, old, w1_dir = load(path)
    root = _dest(dest if dest else build.OUT / w1["suite"])
    free = {b["id"]: b.get("free") for b in old.get("boards", [])}
    for b in w1["boards"]:
        d = root / b["id"]
        _fresh_copy(Path(old_root) / b["id"], d)
        overlay(b, w1_dir, d)
    man = {k: v for k, v in old.items() if k != "boards"}
    man.update(name=w1["suite"], ids=list(old["ids"]), w1=True,
               boards=[{**b, "free": free.get(b["id"])} for b in w1["boards"]])
    return man, root
