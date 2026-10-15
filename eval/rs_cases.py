"""Rule-set suites of evaluator e9 (program.md Goal contract "Rule sets", approved 2026-10-14; task pcb-mrxc): build the
boards of an rs suite under runs/, the old case plus the board's rule set and designer list.

An rs suite (eval/suites/rs/<suite>/<suite>.json, written once by `python -m eval.rulesets freeze`) names its old
suite by manifest path and sha256 (successor_of) and lists per board the sha256 of every file of its case: the old
suite's files byte for byte, except input.kicad_pro, which is the board's rule set, plus input.kicad_dru (the rule
set's width and part rules), input.rules.json (each value and its reason) and input.designer.json (the designer's own
errors under that rule set, eval.metrics.split_errors). The router routes to the rule set and eval.metrics checks
against it. Budget, ids and free parts stay in the old manifest. The rs form of a suite is also the e9 form of its w1
form (e8): the same boards and input boards; e8's rule and neck files are replaced by the rule set.

cases(rs, dest)            dev suites (eval.run_suite): eval.suites.build.materialize of the old suite (hash-
                           checked), each case copied to dest/<id>/, the rs files put over it, every listed file
                           checked by sha256.
place_view(rs, old, dest)  placement suites (eval.place_suite): the same from the old board folders; returns the
                           manifest place_suite reads (ids and free from the old one, boards[].sha256 from the rs one).
Any mismatch, a board missing on either side or a board without one of its four rs files raises RSError: a rule-set
board is never scored without its rule set or its designer list. A destination under eval/suites/ is refused.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from eval.suites import build

ROOT = build.ROOT
SUITES = (ROOT / "eval" / "suites").resolve()
RS = SUITES / "rs"
OVERLAY = ("input.kicad_pro", "input.kicad_dru", "input.rules.json", "input.designer.json",
           "input.required.json",  # e9 (pcb-h325): the designer's required connections (eval/connectivity.py)
           "input.layout.json")  # e9 (pcb-h325 2-ii): the designer's four layout numbers (eval/layout.py)


class RSError(RuntimeError):
    pass


def resolve(name) -> str:
    """The manifest path of an rs suite given by its bare name (dev-v2-rs); any other name unchanged."""
    p = RS / str(name) / f"{name}.json"
    return str(p) if not str(name).endswith(".json") and p.is_file() else str(name)


def is_rs(man: dict) -> bool:
    return man.get("form") == "rs"


def load(path) -> tuple[dict, dict, Path]:
    """(rs manifest, old manifest, rs folder). The old manifest must have the sha256 the rs one names, both must hold
    the same boards, and every rs board must list its four rs files."""
    p = Path(path)
    rs = json.loads(p.read_text())
    if not is_rs(rs):
        raise RSError(f"{p}: not an rs suite (form {rs.get('form')!r})")
    s = rs.get("successor_of") or {}
    old_p = ROOT / str(s.get("manifest", ""))
    if not s.get("manifest") or not old_p.is_file() or build.sha256(old_p) != s.get("sha256"):
        raise RSError(f"{rs.get('suite')}: old manifest {s.get('manifest')} missing or not sha256 {s.get('sha256')}")
    old = json.loads(old_p.read_text())
    old_ids = old["ids"] if "ids" in old else [b["id"] for b in old["boards"]]
    ids = [b["id"] for b in rs["boards"]]
    if sorted(old_ids) != sorted(ids) or len(set(ids)) != len(ids):
        raise RSError(f"{rs.get('suite')}: boards differ from {s.get('suite')}: {sorted(set(old_ids) ^ set(ids))[:5]}")
    short = [b["id"] for b in rs["boards"] if any(n not in b.get("sha256", {}) for n in OVERLAY)]
    if short:
        raise RSError(f"{rs.get('suite')}: rs files not all listed for {short[:5]}")
    return rs, old, p.parent


def _dest(dest) -> Path:
    d = Path(dest).resolve()
    if d == SUITES or SUITES in d.parents:
        raise RSError(f"refused: {dest} is under eval/suites/ (rs boards are built under runs/)")
    return d


def overlay(board: dict, rs_dir: Path, case_dir: Path) -> None:
    """Put the board's rs files over its copied old case, each only after its sha256 is the listed one; then every
    file the rs manifest lists for the board must be in case_dir with its sha256, and no other file may be there."""
    want = board["sha256"]
    for name in OVERLAY:
        f = Path(rs_dir) / board["id"] / name
        if not f.is_file() or build.sha256(f) != want.get(name):
            raise RSError(f"{board['id']}/{name}: missing or not the sha256 the rs manifest lists")
        shutil.copyfile(f, case_dir / name)
    bad = sorted(n for n, h in want.items() if not (case_dir / n).is_file() or build.sha256(case_dir / n) != h)
    extra = sorted(f.name for f in case_dir.iterdir() if f.is_file() and f.name not in want)
    if bad or extra:
        raise RSError(f"{board['id']}: missing or sha256 mismatch for {bad}; files not listed: {extra}")


def _fresh_copy(src: Path, d: Path) -> None:
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(src, d)


def cases(path, dest=None, old_root=None) -> list[dict]:
    """The cases of an rs dev suite, as build.materialize returns them, with input and reference under dest."""
    rs, _old, rs_dir = load(path)
    root = _dest(dest if dest else build.OUT / rs["suite"])
    old_cases = {c["id"]: c for c in build.materialize(str(ROOT / rs["successor_of"]["manifest"]), old_root)}
    out = []
    for b in rs["boards"]:
        c = old_cases[b["id"]]
        d = root / b["id"]
        _fresh_copy(Path(c["input"]).parent, d)
        overlay(b, rs_dir, d)
        out.append({**c, "input": str(d / "input.kicad_pcb"),
                    "reference": str(d / "reference.kicad_pcb") if c.get("reference") else None, "rs": True})
    return out


def place_view(path, old_root, dest=None) -> tuple[dict, Path]:
    """(manifest for eval.place_suite.run, boards root) of an rs placement suite; the boards are built under dest."""
    rs, old, rs_dir = load(path)
    root = _dest(dest if dest else build.OUT / rs["suite"])
    free = {b["id"]: b.get("free") for b in old.get("boards", [])}
    for b in rs["boards"]:
        d = root / b["id"]
        _fresh_copy(Path(old_root) / b["id"], d)
        overlay(b, rs_dir, d)
    man = {k: v for k, v in old.items() if k != "boards"}
    man.update(name=rs["suite"], ids=list(old["ids"]), rs=True,
               boards=[{**b, "free": free.get(b["id"])} for b in rs["boards"]])
    return man, root
