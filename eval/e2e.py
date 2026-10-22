"""End-to-end score of ONE placed board (docs/PCB_END_TO_END.md sections 3-4). Placement scorer p1 (the p1 line of
eval/RELEASES; eval/PROTOCOL.md section 11); the tiers are evaluator e6's (eval.metrics).

  uv run python -m eval.e2e INPUT.kicad_pcb FIXED.json PLACED.kicad_pcb WORKDIR
                            [--router-commit SHA] [--eval-commit SHA] [--budget-s N] [--seed N]

P0 = eval.placement.check(input, placed, fixed). P0 fail: the result is void (P0_ok false with the reasons, T2 = 0,
a T0 failure) and the inner router is NOT run. P0 pass: the pinned inner router routes a copy of the placed board,
then eval.metrics.tiers gives T0..T5 with the placed board as the router's input (T0 is against the placed board;
P0 has already compared it with the input). T5 carries the absolute routed length in mm (T5_length_mm): the ratio
to half-perimeter wirelength changes with the placement.

The inner router never runs from the main tree's router/. tree() extracts router/ at the pinned router commit and
eval/, tools/, pyproject.toml, uv.lock at the pinned evaluator commit with git archive (which only reads .git)
into runs/eval/_trees/, checks every file against the commits' blobs, and the router's command runs with that
directory as its cwd. The pin is INNER_ROUTER, the only place its default lives.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import tarfile
import threading
import time
from pathlib import Path

from . import drc, e2e_kinds, metrics, placement
from .widths import NECKS_SUFFIX

ROOT = Path(__file__).resolve().parent.parent
TREES = ROOT / "runs" / "eval" / "_trees"
SCORER = "p1"
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")
# e8: the neck file (eval.widths.neck_exempt) travels with the board; e9: so does the designer list
CARRY_EXTS = PROJECT_EXTS + (NECKS_SUFFIX, metrics.DESIGNER_SUFFIX, metrics.connectivity.REQUIRED_SUFFIX,
                             metrics.layout.LAYOUT_SUFFIX)  # e9: the four layout numbers in every placement row too
BASE_PATHS = ("eval", "tools", "pyproject.toml", "uv.lock")
# The pinned inner router: its default is here and nowhere else. fr-keepout v21 (f5d8428) is the line's frozen
# version and the pin of eval/suites/place-v1.json (eval/tests/test_place_v1.py keeps the two equal). eval_commit is
# the evaluator the router imports (eval.drc, eval.metrics, ...): cce1b7c, the release commit of the e6 line in
# eval/RELEASES, the evaluator v21 ran with in the suite's reference run (runs/eval/place-v1-reference-v21-e6).
INNER_ROUTER = {
    "name": "fr-keepout v21", "commit": "f5d8428", "eval_commit": "cce1b7c", "budget_s": 300.0, "seed": 0,
    "command": ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}"],
}
PIN_KEYS = ("name", "commit", "eval_commit", "budget_s", "seed", "command")
DETAIL_KEYS = ("required", "unconnected_legal", "error_types", "shorts", "deleted_copper", "stripped_zone_fills",
               "capped_types", "wirelength_mm", "hpwl_mm", "integrity", "error", "neck_check", "track_width_limit",
               "rule_set", "counted_types", "left_out", "designer_capped", "teardrops",
               "required_joins", "layout", "zone_refill",
               "cap_rerun", "cap_unknown", "cap_counted",  # e9 (R9-R11: KiCad report limits)
               "structure",  # e11 (pcb-nc4l): the structure score, shown, counts for nothing
               "added_zones",  # e11 (pcb-nc4l part 4): the pour rule records (eval/pours.py), boards with an added zone only
               "tidy")  # e12 (pcb-932l): the tidiness numbers against the designer's, shown (eval/tidy.py)
_WARM_LOCK = threading.Lock()


class TreeError(RuntimeError):
    """The pinned tree could not be built or does not match its commits."""


def pin(commit=None, eval_commit=None, budget_s=None, seed=None) -> dict:
    """INNER_ROUTER with overrides; another router commit does not keep the default's name."""
    p = dict(INNER_ROUTER)
    if commit and commit != p["commit"]:
        p.update(commit=commit, name=f"router@{commit}")
    if eval_commit:
        p["eval_commit"] = eval_commit
    if budget_s is not None:
        p["budget_s"] = float(budget_s)
    if seed is not None:
        p["seed"] = int(seed)
    return p


# ---------------------------------------------------------------- pinned trees (git archive)

def _git(*args: str) -> bytes:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    if r.returncode != 0:
        raise TreeError(f"git {' '.join(args[:3])}: {r.stderr.decode(errors='replace').strip()[-300:]}")
    return r.stdout


def _blobs(commit: str, paths) -> dict[str, tuple[str, str]]:
    """{path: (mode, blob sha)} of the commit's files under paths."""
    out = {}
    for rec in _git("ls-tree", "-r", "-z", "--full-tree", commit, "--", *paths).decode().split("\0"):
        if not rec:
            continue
        meta, name = rec.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            out[name] = (mode, sha)
    return out


def _blob_sha(path: Path, mode: str) -> str:
    data = os.readlink(path).encode() if mode == "120000" else path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def verify_tree(d: Path, parts) -> list[str]:
    """Files of d that differ from, are missing from or are extra to the commits' trees; parts = [(commit, paths)].
    Empty = d holds exactly those files (__pycache__ aside)."""
    want: dict[str, tuple[str, str]] = {}
    for commit, paths in parts:
        want.update(_blobs(commit, paths))
    bad = [n for n, (mode, sha) in want.items()
           if not ((d / n).is_file() or (d / n).is_symlink()) or _blob_sha(d / n, mode) != sha]
    for top in sorted({n.split("/")[0] for n in want}):
        if (d / top).is_dir():
            for f in (d / top).rglob("*"):
                rel = f.relative_to(d).as_posix()
                if (f.is_file() or f.is_symlink()) and "__pycache__" not in f.parts and rel not in want:
                    bad.append("extra:" + rel)
    return bad


def tree(commit: str, eval_commit: str | None = None, root: Path | None = None) -> Path:
    """Directory with router/ at `commit` and eval/, tools/, pyproject.toml, uv.lock at `eval_commit` (default: the
    same commit, a candidate's own tree). Built once per pair of commits; verified on every call."""
    full = _git("rev-parse", f"{commit}^{{commit}}").decode().strip()
    base = _git("rev-parse", f"{eval_commit}^{{commit}}").decode().strip() if eval_commit else full
    parts = [(base, BASE_PATHS), (full, ("router",))]
    d = (root or TREES) / (full[:12] if base == full else f"{full[:12]}-eval-{base[:12]}")
    if not (d / ".tree.json").exists():
        tmp = d.with_name(f"{d.name}.tmp{os.getpid()}-{threading.get_ident()}")
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        for c, paths in parts:
            with tarfile.open(fileobj=io.BytesIO(_git("archive", "--format=tar", c, "--", *paths))) as tf:
                tf.extractall(tmp, filter="tar")
        (tmp / ".tree.json").write_text(json.dumps({"router_commit": full, "eval_commit": base,
                                                    "eval_paths": list(BASE_PATHS)}))
        try:
            tmp.rename(d)
        except OSError:  # another worker built it first
            shutil.rmtree(tmp, ignore_errors=True)
    bad = verify_tree(d, parts)
    if bad:
        raise TreeError(f"{d}: {len(bad)} files differ from the pinned commits (first: {bad[:3]})")
    return d


def child_env() -> dict:
    return {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}  # uv makes the tree's own environment


def warm_tree(d: Path, timeout: float = 900.0) -> None:
    """Create the tree's uv environment once, outside any board's time budget."""
    with _WARM_LOCK:
        if (d / ".warm").exists():
            return
        r = subprocess.run(["uv", "run", "python", "-c", "import router, eval"], cwd=d, env=child_env(),
                           capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise TreeError(f"uv run in {d} failed: {(r.stderr or r.stdout).strip()[-300:]}")
        (d / ".warm").write_text(time.strftime("%Y-%m-%dT%H:%M:%S") + "\n")


# ---------------------------------------------------------------- running commands

def run_command(cmd: list[str], cwd: Path, limit_s: float, log: Path) -> tuple[str, float]:
    """As eval.run_suite.run_command (wall limit, whole process group killed), without VIRTUAL_ENV.
    Status: "ok", "exit N" or "timeout"."""
    t0 = time.monotonic()
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True,
                             env=child_env())
        try:
            rc = p.wait(timeout=limit_s)
            status = "ok" if rc == 0 else f"exit {rc}"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            status = "timeout"
    return status, time.monotonic() - t0


def copy_board(src: Path, dst: Path) -> Path:
    """The board and the project files next to it."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    for ext in CARRY_EXTS:
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    return dst


def input_rules(input_board, placed: Path) -> None:
    """e8, w1 boards only (R16 of REVIEW c20261014-141430), and e9 rule-set boards: the INPUT's rule files beside the
    placed board, over any a placer wrote, so a placer never sets its own width limit or rule set; a placed
    .kicad_dru goes when the input has none."""
    inp, placed = Path(input_board).resolve(), Path(placed)
    for ext in PROJECT_EXTS:
        src, dst = inp.with_suffix(ext), placed.with_suffix(ext)
        if src.is_file():
            if src != dst.resolve():
                shutil.copyfile(src, dst)
        else:
            dst.unlink(missing_ok=True)


def route(placed: Path, work: Path, pin: dict) -> dict:
    """The pinned inner router on a copy of the placed board, from its pinned tree.
    {"status", "wall_s", "routed": Path or None, "tree"}; a run that hits the budget is "timeout"."""
    d = tree(pin["commit"], pin.get("eval_commit"))
    warm_tree(d)
    inp, out = copy_board(Path(placed), work / "placed.kicad_pcb"), work / "routed.kicad_pcb"
    out.unlink(missing_ok=True)
    fill = {"input": str(inp), "output": str(out), "budget_s": f"{float(pin['budget_s']):g}", "seed": str(pin["seed"])}
    status, wall = run_command([str(a).format(**fill) for a in pin["command"]], d, float(pin["budget_s"]),
                               work / "router.log")
    return {"status": status, "wall_s": round(wall, 3), "routed": out if out.is_file() else None,
            "tree": str(d.relative_to(ROOT)) if d.is_relative_to(ROOT) else str(d)}


# ---------------------------------------------------------------- the score

def void_tiers(flags: list[str], t2: float | None, runtime_s=None, error: str | None = None) -> dict:
    return {"evaluator": metrics.EVALUATOR, "T0_integrity_ok": False, "T1_shorts": None, "T2_legal_completion": t2,
            "T3_drc_errors": None, "T3_all": None, "T4_constraint_violations": None, "T5_length_mm": None,
            "T5_wl_ratio": None,
            "T5_vias": None, "T5_runtime_s": runtime_s, "clean_pass": False, "flags": flags,
            "detail": {"error": error} if error else {}}


def score(input_board, fixed, placed_board, workdir, pin: dict | None = None, route_fn=None,
          void_reason: str | None = None) -> dict:
    """The end-to-end row of one board. placed_board None (or a missing file) is a P0 failure; void_reason then
    says why (a placer that failed or wrote no board). route_fn(placed, work, pin) replaces route() in tests."""
    pin = {**INNER_ROUTER, **(pin or {})}
    work = Path(workdir).resolve()
    work.mkdir(parents=True, exist_ok=True)
    row: dict = {"scorer": SCORER, "evaluator": metrics.EVALUATOR, "inner_router": {k: pin[k] for k in PIN_KEYS},
                 "P0_ok": False, "P0_reasons": [], "p0": {}, "router": None, "tiers": None}
    placed = Path(placed_board).resolve() if placed_board else None
    free: set[str] | None = None
    if placed is None or not placed.is_file():
        row["P0_reasons"] = [void_reason or "no placed board"]
    else:
        p0 = placement.check(input_board, placed, fixed, workdir=work, keep_drc_json=work / "p0_drc.json")
        (work / "p0.json").write_text(json.dumps(p0, indent=1, default=str))
        row["P0_ok"], row["P0_reasons"] = bool(p0["P0_ok"]), [str(x)[:200] for x in p0["reasons"][:20]]
        row["p0"] = {"free": p0.get("free"), "fixed": p0.get("fixed"), "n_reasons": len(p0["reasons"]),
                     "parsed_diffs": (p0.get("parsed") or {}).get("n_diffs"),
                     "free_overlap_pairs": (p0.get("overlap") or {}).get("free_pairs"),
                     "no_extent": len(p0.get("no_extent") or [])}
        free = placed_kinds(row, placed, fixed, work / "p0_drc.json")
    if not row["P0_ok"]:  # void: T2 = 0 and a T0 failure; the router is not run
        row["tiers"] = void_tiers(["P0", "T0"], 0.0)
        return row
    assert placed is not None
    for suffix in (NECKS_SUFFIX, metrics.DESIGNER_SUFFIX, metrics.connectivity.REQUIRED_SUFFIX):
        # e8, a w1 board: the input's neck file and rule files beside the board tiers() scores, over any a placer
        # wrote; e9, a rule-set board: the same with its rule set and designer list
        own, beside = Path(input_board).with_suffix(suffix).resolve(), placed.with_suffix(suffix)
        if own.is_file():
            input_rules(input_board, placed)
            if own != beside.resolve():
                shutil.copyfile(own, beside)
        else:
            beside.unlink(missing_ok=True)  # a suite without these files: never a placer's own
    r = (route_fn or route)(placed, work, pin)
    routed = r.get("routed")
    row["router"] = {k: (str(v) if isinstance(v, Path) else v) for k, v in r.items()}
    if r.get("status") != "ok" or routed is None or not Path(routed).is_file():
        why = f"router {r.get('status')}" if r.get("status") != "ok" else "router wrote no board"
        row["tiers"] = void_tiers(["error", "T0"], None, r.get("wall_s"), why)
        return row
    routed = Path(routed)
    for ext in CARRY_EXTS:
        if placed.with_suffix(ext).exists() and not routed.with_suffix(ext).exists():
            shutil.copyfile(placed.with_suffix(ext), routed.with_suffix(ext))
    t = metrics.tiers(placed, routed, runtime_s=r.get("wall_s"))
    t["T5_length_mm"] = t["detail"].get("wirelength_mm")
    t["detail"] = {k: t["detail"][k] for k in DETAIL_KEYS if k in t["detail"]}
    row["tiers"] = t
    err = keep_routed_drc(routed, placed, work / "routed_drc.json")
    if err:
        row["routed_drc_json_error"] = err
    elif (work / "routed_drc.json").is_file():
        routed_kinds(row, routed, work / "routed_drc.json", free)
    return row


def placed_kinds(row: dict, placed: Path, fixed, p0_drc: Path) -> set[str] | None:
    """row["pad_conflicts"] (a count) and its detail from the DRC report P0 took of the placed board; returns the
    free footprints' uuids. Never changes P0_ok or a tier: an error here is recorded, not raised."""
    try:
        items = e2e_kinds.parse(placed)
        free = e2e_kinds.free_of(items, placement.load_fixed(fixed))
        if p0_drc.is_file():
            pc = e2e_kinds.pad_conflicts(json.loads(p0_drc.read_text()), items, free)
            row["pad_conflicts"], row["pad_conflicts_detail"] = pc.pop("n"), pc
        return free
    except Exception as e:  # noqa: BLE001
        row["kinds_error"] = f"placed: {type(e).__name__}: {e}"[:200]
        return None


def routed_kinds(row: dict, routed: Path, routed_drc: Path, free: set[str] | None) -> None:
    """row["t1_kinds"] and row["t3_kinds"] from the routed board's kept DRC report (the tiers stay as they are)."""
    try:
        t, report, items = row["tiers"], json.loads(routed_drc.read_text()), e2e_kinds.parse(routed)
        row["t1_kinds"] = e2e_kinds.t1_kinds(report, items["nets"], items)
        if row["t1_kinds"]["total"] != t["T1_shorts"]:
            row["t1_kinds"]["differs_from_T1"] = True
        if free is not None:
            row["t3_kinds"] = e2e_kinds.t3_kinds(t["detail"].get("error_types"), report, free)
            cy = row["t3_kinds"]["courtyards_overlap"]
            if sum(cy.values()) != row["t3_kinds"]["by_type"].get("courtyards_overlap", 0):
                row["t3_kinds"]["differs_from_T3"] = True
    except Exception as e:  # noqa: BLE001
        row["kinds_error"] = f"routed: {type(e).__name__}: {e}"[:200]


def keep_routed_drc(routed: Path, placed: Path, dest: Path) -> str | None:
    """E0: the routed board's KiCad DRC JSON stays next to its tier vector (the same call as metrics.tiers makes)."""
    try:
        drc.run(routed, rules_from=placed, severity_overrides=metrics.POLICY, keep_json=dest)
    except drc.DRCError as e:
        return str(e)[:200]
    return None


def brief(row: dict) -> dict:
    t = row["tiers"]
    return {"P0_ok": row["P0_ok"], "P0_reasons": row["P0_reasons"][:5], "router": (row["router"] or {}).get("status"),
            "pad_conflicts": row.get("pad_conflicts"), "t1_kinds": row.get("t1_kinds"), "t3_kinds": row.get("t3_kinds"),
            "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"], "T3": t["T3_drc_errors"],
            "T3_all": t.get("T3_all"),
            "T4": t["T4_constraint_violations"], "T5_length_mm": t["T5_length_mm"], "T5_vias": t["T5_vias"],
            "T5_runtime_s": t["T5_runtime_s"], "clean": bool(row["P0_ok"] and t["clean_pass"]), "flags": t["flags"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="End-to-end score of one placed board (e6 draft, informational).")
    ap.add_argument("input")
    ap.add_argument("fixed")
    ap.add_argument("placed", help="the placed board, its .kicad_pro next to it")
    ap.add_argument("workdir")
    ap.add_argument("--router-commit", default=INNER_ROUTER["commit"])
    ap.add_argument("--eval-commit", default=INNER_ROUTER["eval_commit"])
    ap.add_argument("--budget-s", type=float, default=INNER_ROUTER["budget_s"])
    ap.add_argument("--seed", type=int, default=INNER_ROUTER["seed"])
    a = ap.parse_args(argv)
    row = score(a.input, a.fixed, a.placed, a.workdir, pin(a.router_commit, a.eval_commit, a.budget_s, a.seed))
    (Path(a.workdir) / "row.json").write_text(json.dumps(row, indent=1))
    print(json.dumps(brief(row))[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
