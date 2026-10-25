"""The hidden test's runner for placement and joint-search versions (program.md, Plateau and pivot rules: "On the
hidden test, a placement version runs as the champion router does"; eval/PROTOCOL.md §10, placement path).

tools/holdout starts it as it starts eval/holdout.py: the same sandbox, PCB_HOLDOUT and PCB_HOLDOUT_OUT, and the
same last output line  {"boards": N, "candidate": {"mean_t2": x, "t0t1": k}, "reference": {"mean_t2": y, "t0t1": m}}
  tools/holdout plumbing NAME --need better python3 eval/holdout_place.py \
      --candidate router/candidates/joint-search.json@e1d8e17 --reference grid
  options: --reference grid | <spec path>@<commit> (default grid), --jobs J (default 4), --keep N (default 40)

It scores nothing by itself: P0, the pinned inner router and the tiers are scorer p1's (eval.place_suite.one_board,
eval.e2e.score), the verdict numbers are eval.holdout's (side_stats, verdict), the conversion is the suite's frozen
copy (eval.place_v1_make_input.convert) and the keep rule is eval.make_place_v1.passes.

1. Code. A side is `grid` (eval.grid_pack, the suite's champion until a placer is promoted) or <spec path>@<commit>
   of a placer-form candidate: its command gets {budget_s} = 300 and {seed} = 0 and runs in the candidate's own tree
   (eval.e2e.tree of its commit) under a 300 s cap, as p1 runs a placer. The pin is eval.e2e.INNER_ROUTER, run from
   its pinned tree. Trees are built under PCB_HOLDOUT_OUT/trees (the repository is read-only here), and commands
   that start with "uv run python" run under this interpreter (no network for uv), as in eval/holdout.py. The run
   stops (exit 2) when a side's or the pin's uv.lock pins a package that HEAD's uv.lock does not pin the same way.
   What a candidate starts itself goes the same way (release h2): after that lock check a stand-in named uv is
   put first on PATH for every process of the run (PCB_HOLDOUT_OUT/bin/uv). `uv run python <args>` runs <args>
   under this interpreter; every other uv call is refused with exit 2 and one line on stderr, so no package can
   enter this way. Per call it appends "start" and then "ok" or the exit code to PCB_HOLDOUT_OUT/uv-standin.log,
   and the summary line has two totals: calls, and failed = the calls that did not end with exit 0 (a non-zero
   exit, a refused call, or a call killed before its end, as at its caller's time limit). The run stops
   (exit 2) when a child process does not find the stand-in as its uv.
2. Gate: the canary gate (PROTOCOL §3), as in eval/holdout.py; a failure ends the run without a verdict (exit 4).
3. Boards. Every PCB_HOLDOUT/*/unrouted.kicad_pcb goes through the frozen conversion (reference = the human
   placement, input = the free parts below the outline, fixed.json) and then through finish(): the two steps
   the suite's build ran on the conversion's output (input and reference saved once more by pcbnew; both
   project files = the one pcbnew writes on the raw board's first save). Then place-v1's filters, in order:
   a. the conversion works and writes its 5 files (it refuses duplicate footprint uuids);
   b. 2 or 4 copper layers; 20 to 300 footprints; at least 3 free parts; no all-zero footprint uuid;
   c. KiCad DRC of the human placement has no error of the pool screen's copper types (COPPER);
   d. the keep rule of eval/make_place_v1.py: the human placement passes P0 and the pin gives T0 ok, T1 = 0 and
      T2 = 1 on it; a board that fails after routing is routed once more and stays when one of the two passes.
      This is the only filter that routes: one or two 300 s runs of the pin per board that reaches it;
   e. one board per source repository (metadata.normalized.json "source"), the one with more footprints.
   The kept boards are put in a fixed seeded order (ORDER_SEED) and the first --keep of them are scored.
   Filters a to c and e re-state the builder's pool screen (scripts/c6x_screen.py, place_candidates.py,
   place_v1_build.py at the suite's build), which eval/ did not hold; its "not in the dev pool" and "not in
   smoke-v1" rules have no meaning on hidden boards and are not applied.
   A board that a filter drops is not part of the suite: it is in neither side's rows and not in N.
4. Sides. Each kept board: placer (or grid packing), P0, the pin for 300 s, e6's tiers against the placed board:
   one p1 row per side. A P0 failure (also: a placer that fails, hits its cap or writes no board; a grid that does
   not fit) is T2 = 0 and a T0 failure. A board's two runs are queued back to back, A/B and B/A alternately, J at a
   time, each worker on its own physical cores of the referee cores.
   Every placed board (a placer's, the grid's, the human placement in the keep rule) gets the INPUT's .kicad_pro
   (and .kicad_dru when the input has one) beside it over any file a placer wrote, before P0 (hidden_score), as
   eval.place_suite.one_board does on e8's w1 suites: a placer never sets its own width limit.
5. Verdict: eval.holdout.verdict on the two sides' rows. A scorer error on one side of a board, or a grid packing
   that ends in an error (not "no fit"), ends the run without a verdict (exit 3); no board kept: exit 5, no verdict.
   Width form C, as eval/holdout.py's section 5: the summary line carries width_form; a converted board with a neck
   file, or a scored row with the neck check on or a limit other than "1B", ends the run with exit 6, no verdict.
Private files in PCB_HOLDOUT_OUT: screen.jsonl, rows-filter.jsonl, rows-candidate.jsonl, rows-reference.jsonl,
summary.json. stdout has a start line, a summary line of counts and the verdict line; stderr has progress lines.
None of them names a board. The stand-in's two files are private too: bin/uv and uv-standin.log.
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import queue
import random
import shlex
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if not __package__ and sys.path and Path(sys.path[0] or ".").resolve() == Path(__file__).resolve().parent:
    # Run as a script: Python put eval/ first on sys.path; put the repo root there instead, as -m does from it.
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

from eval import holdout as H  # noqa: E402  (standard library only at import, so the system python3 can load it)

SIDES = H.SIDES
GRID = "grid"
KEEP = 40
ORDER_SEED = 1  # the fixed order of the kept boards; frozen with the release
LAYERS = (2, 4)
FOOTPRINTS = (20, 300)
MIN_FREE = 3
ZERO_UUID = "00000000-0000-0000-0000-000000000000"
# the pool screen's "input_errors" types (scripts/c6x_screen.py COPPER when place-v1's pool was screened)
COPPER = frozenset({
    "clearance", "shorting_items", "tracks_crossing", "hole_clearance", "hole_to_hole", "copper_edge_clearance",
    "track_width", "via_diameter", "annular_width", "starved_thermal", "track_dangling", "via_dangling",
    "zones_intersect", "isolated_copper", "min_resolved_spokes"})


def _reexec_in_venv() -> None:
    """tools/holdout may start this with the system python3, which lacks shapely/numpy: switch to the .venv."""
    py = H.VENV / "bin" / "python"
    if py.exists() and Path(sys.prefix).resolve() != H.VENV.resolve():
        os.execv(str(py), [str(py), str(Path(__file__).resolve()), *sys.argv[1:]])


def progress(msg: str) -> None:
    print(f"[holdout-place] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- code

def lock_pins(text: str) -> set[tuple[str, str]]:
    import tomllib

    return {(p["name"], str(p.get("version", ""))) for p in tomllib.loads(text).get("package", [])}


def lock_conflicts(commits: list[str]) -> list[str]:
    """Packages that a commit's uv.lock pins and HEAD's uv.lock (what the .venv is built from) does not pin so."""
    head = lock_pins(H.git("show", "HEAD:uv.lock"))
    return sorted({f"{c[:7]}: {n} {v}" for c in commits for n, v in lock_pins(H.git("show", f"{c}:uv.lock")) - head})


UV_LOG = "uv-standin.log"
# The stand-in's text; {log} and {py} are shell-quoted absolute paths (install_uv_standin).
UV_STANDIN = """#!/bin/sh
# Stand-in for uv in the hidden test's sandbox (eval/holdout_place.py, release h2): no network, no package enters.
# `uv run python <args>` runs <args> under the runner's interpreter; every other call is refused.
echo start >> {log}
if [ "$1" = run ] && [ "$2" = python ]; then
  shift 2
  {py} "$@"
  rc=$?
else
  echo "uv stand-in (hidden test): only 'uv run python <args>' runs here" >&2
  rc=2
fi
if [ "$rc" -eq 0 ]; then echo ok >> {log}; else echo "$rc" >> {log}; fi
exit "$rc"
"""


def install_uv_standin(out: Path, py: str) -> Path:
    """Write the stand-in as out/bin/uv and put out/bin first on this process's PATH. Every command of the run
    inherits it (eval.e2e.child_env keeps PATH), and so does what a candidate starts with a copy of its own
    environment. Returns the call log, out/uv-standin.log."""
    out = Path(os.path.abspath(out))
    log, bindir = out / UV_LOG, out / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    (bindir / "uv").write_text(UV_STANDIN.format(log=shlex.quote(str(log)), py=shlex.quote(str(py))))
    os.chmod(bindir / "uv", 0o755)
    rest = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p and p != str(bindir)]
    os.environ["PATH"] = os.pathsep.join([str(bindir), *rest])
    return log


def uv_standin_works(log: Path) -> bool:
    """True when a child process that calls `uv` gets the stand-in (not another uv further down PATH, as it would
    where the folder forbids execution) and Python runs through it. The self-test's own lines leave the log."""
    from eval import e2e

    try:
        r = subprocess.run(["uv", "run", "python", "-c", "print('uv-standin-ok')"], env=e2e.child_env(),
                           capture_output=True, text=True, timeout=120)
        lines = log.read_text().split()
    except (OSError, subprocess.SubprocessError):
        return False
    finally:
        log.unlink(missing_ok=True)
    return r.returncode == 0 and r.stdout.strip() == "uv-standin-ok" and lines == ["start", "ok"]


def uv_totals(log: Path) -> dict:
    """calls: every call of the stand-in. failed: the calls that did not end with exit 0 (a non-zero exit, a
    refused call, or a call killed before its end, as at its caller's time limit)."""
    try:
        lines = log.read_text().split()
    except OSError:
        lines = []
    calls = lines.count("start")
    return {"calls": calls, "failed": calls - lines.count("ok")}


def placer_command(cmd: list[str], cap_s: float, py: str) -> list[str]:
    """A spec's command as p1 runs it: {budget_s} = the cap, {seed} = 0; {input} {fixed} {output} stay for
    eval.place_suite.place. Python commands run under `py` (eval.holdout.command)."""
    return H.command([str(a).replace("{budget_s}", f"{cap_s:g}").replace("{seed}", "0") for a in cmd], py)


def make_route(trees: Path, py: str):
    """eval.e2e.route for this sandbox: the pin's tree under `trees`, its command under `py`, no uv."""
    from eval import e2e

    def route(placed, work, pin):
        d = e2e.tree(pin["commit"], pin.get("eval_commit"), root=trees)
        inp, out = e2e.copy_board(Path(placed), work / "placed.kicad_pcb"), work / "routed.kicad_pcb"
        out.unlink(missing_ok=True)
        fill = {"input": str(inp), "output": str(out), "budget_s": f"{float(pin['budget_s']):g}",
                "seed": str(pin["seed"])}
        cmd = H.command([str(a).format(**fill) for a in pin["command"]], py)
        status, wall = e2e.run_command(cmd, d, float(pin["budget_s"]), work / "router.log")
        return {"status": status, "wall_s": round(wall, 3), "routed": out if out.is_file() else None, "tree": str(d)}

    return route


def prepare_code(sides: dict, pin: dict, out: Path):
    """Build the pin's and the candidates' trees under out/trees; return the score function (p1's, routed here)."""
    from eval import e2e, place_suite

    trees = out / "trees"
    e2e.tree(pin["commit"], pin.get("eval_commit"), root=trees)
    for s in sides.values():
        if s["source"] == "placer":
            s["tree"] = str(e2e.tree(s["commit"], root=trees))
            s["cmd"] = placer_command(s["spec"]["command"], place_suite.PLACER_CAP_S, sys.executable)
    return hidden_score(functools.partial(e2e.score, route_fn=make_route(trees, sys.executable)))


def hidden_score(score_fn):
    """e8 (REVIEW c20261014-145507 R19, R24): score_fn with the INPUT's rule files beside the placed board first.
    eval.placement.check compares the rule files, so they must be the input's BEFORE P0 (eval.e2e.score's own
    input_rules call comes after it and only on boards with a neck file): a placer that writes a thinner .kicad_pro
    passes P0 and is scored with the input's file here, as on the w1 suites. Keyed on the hidden run, not on a neck
    file (a hidden board has none, form C)."""
    from eval import e2e

    def score(input_board, fixed, placed_board, workdir, **kw):
        if placed_board and Path(placed_board).is_file():
            e2e.input_rules(input_board, Path(placed_board))
        return score_fn(input_board, fixed, placed_board, workdir, **kw)

    return score


def canary_gate(out: Path) -> tuple[bool, dict]:
    from eval import run_canaries

    g = run_canaries.run(out / "canaries")  # PROTOCOL §3, in this sandbox, before anything is scored
    gate = {k: g.get(k) for k in ("total", "flagged", "false_positives")}
    ok = g.get("flagged") == g.get("total") and not g.get("false_positives") and (g.get("total") or 0) >= 10
    return ok, gate


def pool(jobs: int) -> ThreadPoolExecutor:
    """J workers, each on its own physical cores of this process's CPUs (as eval.place_suite.run with --cpus)."""
    from eval import place_suite

    groups: queue.Queue = queue.Queue()
    for g in (place_suite.cpu_groups(sorted(os.sched_getaffinity(0)), jobs) if jobs > 1 else []):
        groups.put(g)

    def init():  # a thread's affinity is its own on Linux; the commands it starts inherit it
        if not groups.empty():
            os.sched_setaffinity(0, groups.get())

    return ThreadPoolExecutor(max_workers=max(1, jobs), initializer=init)


# ---------------------------------------------------------------- boards and filters

def repository(src: Path) -> str | None:
    try:
        v = json.loads((src / "metadata.normalized.json").read_text()).get("source")
    except (OSError, ValueError, AttributeError):
        return None
    return v.rstrip("/").lower() if isinstance(v, str) and v.strip() else None


def static_why(summary: dict, uuids: list[str], copper_errors: int = 0) -> str | None:
    """The filter (b or c of the module text) that drops a converted board, or None when it stays."""
    n = summary["free"] + summary["fixed"]
    if summary["layers"] not in LAYERS:
        return "layers"
    if not FOOTPRINTS[0] <= n <= FOOTPRINTS[1]:
        return "footprint range"
    if summary["free"] < MIN_FREE:
        return "free parts under 3"
    if ZERO_UUID in uuids:
        return "zero uuid"
    if copper_errors:
        return "input errors"
    return None


def finish(unrouted: Path, d: Path) -> None:
    """What place-v1's build did to the conversion's output before the boards were hashed (the builder's
    scripts/place_canon.py, canon and fixpro): input and reference are saved once more by pcbnew, because the
    first save of a KiCad 4/5 board keeps its old layer names and P0 would read that as a difference; then
    both get the project file pcbnew writes when it saves the raw board. No geometry is edited."""
    from eval import kicad_py

    for n in ("input", "reference"):
        orig = d / f"{n}.orig.kicad_pcb"
        shutil.move(d / f"{n}.kicad_pcb", orig)
        kicad_py.run("resave", orig, d / f"{n}.kicad_pcb", timeout=H.PREP_TIMEOUT_S)
    t = d / "raw-save"
    t.mkdir()
    kicad_py.run("resave", unrouted, t / "reference.kicad_pcb", timeout=H.PREP_TIMEOUT_S)
    for ext in (".kicad_pro", ".kicad_prl"):
        for n in ("input", "reference"):
            if (t / f"reference{ext}").exists():
                shutil.copyfile(t / f"reference{ext}", d / f"{n}{ext}")
    shutil.rmtree(t)


def screen(src: Path, d: Path) -> dict:
    """Convert one board into d and apply the filters that route nothing (a, b, c)."""
    from eval import drc, make_place_v1, place_v1_make_input

    rec: dict = {"board": src.name, "ok": False, "why": None, "repository": repository(src)}
    try:
        s = place_v1_make_input.convert(src / "unrouted.kicad_pcb", d)
        finish(src / "unrouted.kicad_pcb", d)
        missing = [f for f in make_place_v1.FILES if not (d / f).is_file()]
        if missing:
            raise RuntimeError(f"the conversion wrote no {missing[0]}")
        fixed = json.loads((d / "fixed.json").read_text())
        uuids = [str(f["uuid"]) for f in fixed["fixed"] + fixed["free"]]
        rec.update(footprints=s["free"] + s["fixed"], free=s["free"], layers=s["layers"])
        why = static_why(s, uuids)
        if why is None:
            r = drc.run(d / "reference.kicad_pcb", timeout=H.PREP_TIMEOUT_S)
            rec["input_errors"] = sum(c.get("error", 0) for t, c in r["by_type"].items() if t in COPPER)
            why = static_why(s, uuids, rec["input_errors"])
    except Exception as e:  # noqa: BLE001 - a board that cannot be converted or checked is not in the suite
        why, rec["error"] = f"conversion or input DRC failed ({type(e).__name__})", str(e)[:300]
    rec["why"], rec["ok"] = why, why is None
    return rec


def keep_rule(run) -> tuple[bool, list[dict]]:
    """eval.make_place_v1.KEEP_RULE on one board; run(n) scores the human placement with the pin (n = 1, 2).
    A P0 failure routes nothing and is not run again."""
    from eval.make_place_v1 import passes

    rows = [run(1)]
    if not passes(rows[0]) and rows[0]["P0_ok"]:
        rows.append(run(2))
    return any(passes(r) for r in rows), rows


def one_per_repository(recs: list[dict]) -> list[dict]:
    """One board per source repository, the one with more footprints (ties: the later id), as place-v1's build;
    a board without a repository stands alone."""
    best: dict[str, dict] = {}
    for r in recs:
        k = r.get("repository") or f"\0{r['board']}"
        if k not in best or (r["footprints"], r["board"]) > (best[k]["footprints"], best[k]["board"]):
            best[k] = r
    return sorted(best.values(), key=lambda r: r["board"])


def order(ids, keep: int = KEEP, seed: int = ORDER_SEED) -> list[str]:
    """The fixed seeded order of the kept boards, cut to the first `keep`."""
    out = sorted(ids)
    random.Random(seed).shuffle(out)
    return out[:max(0, keep)]


def board_row(bid: str, cfg: dict, score_fn) -> dict:
    """One p1 row (eval.place_suite.one_board) with the load and the harness-exception mark."""
    from eval import place_suite

    row = place_suite.one_board(bid, cfg, score_fn)
    row["load"] = [round(x, 2) for x in os.getloadavg()]
    status = str((row.get("placer") or {}).get("status") or "")
    row["harness_exception"] = bool(row.get("scorer_error") or (cfg["source"] == GRID and status.startswith("error")))
    return row


def side_counts(rows: list[dict]) -> dict:
    """eval.place_suite.summarize with its board lists as counts (stdout names no board)."""
    from eval import place_suite

    return {k: (len(v) if isinstance(v, list) else v) for k, v in place_suite.summarize(rows).items()}


def write_rows(path: Path, rows: list[dict]) -> None:
    with open(path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, default=str) + "\n")


# ---------------------------------------------------------------- the run

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The hidden test's runner for placement versions (PROTOCOL §10)")
    ap.add_argument("--candidate", required=True, help="<spec path>@<commit> of a placer-form candidate")
    ap.add_argument("--reference", default=GRID, help="grid (default) or <spec path>@<commit>")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--keep", type=int, default=KEEP, help="score the first N kept boards of the fixed order")
    a = ap.parse_args(argv)
    try:
        hold, out = Path(os.environ["PCB_HOLDOUT"]), Path(os.environ["PCB_HOLDOUT_OUT"])
    except KeyError as e:
        print(f"holdout_place: {e.args[0]} is not set (tools/holdout sets it)", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    boards = sorted(p.parent for p in hold.glob("*/unrouted.kicad_pcb"))
    if not boards:
        print(f"holdout_place: no */unrouted.kicad_pcb under {hold}", file=sys.stderr)
        return 2
    from eval import e2e, metrics, place_suite

    t_start = time.monotonic()
    cpus = H.pin_cores()
    head = H.git("rev-parse", "HEAD")
    pin = dict(e2e.INNER_ROUTER)
    cap = place_suite.PLACER_CAP_S
    sides: dict[str, dict] = {}
    for s, arg in (("candidate", a.candidate), ("reference", a.reference)):
        sides[s] = ({"name": "grid packing", "source": GRID, "commit": None} if arg == GRID
                    else {**H.resolve(arg), "source": "placer"})
    if sides["candidate"]["source"] == GRID:
        print("holdout_place: the candidate is a <spec path>@<commit>, not grid", file=sys.stderr)
        return 2
    bad = lock_conflicts([pin["eval_commit"]] + [s["commit"] for s in sides.values() if s["commit"]])
    if bad:
        print(f"holdout_place: uv.lock of a side or of the pin is not HEAD's for {bad[:5]}", file=sys.stderr)
        return 2
    uv_log = install_uv_standin(out, sys.executable)
    if not uv_standin_works(uv_log):
        print("holdout_place: a child process does not find the uv stand-in as its uv", file=sys.stderr)
        return 2
    meta = {"holdout": "start", "path": "placement", "boards": len(boards), "keep": a.keep, "order_seed": ORDER_SEED,
            "jobs": a.jobs, "cpus": len(cpus), "scorer": e2e.SCORER, "evaluator": metrics.EVALUATOR,
            "eval_commit": head[:12], "placer_cap_s": cap,
            "inner_router": f"{pin['name']} {pin['commit']} eval {pin['eval_commit']} {float(pin['budget_s']):g} s",
            **{k: s["name"] + (f" {s['commit'][:7]}" if s["commit"] else "") for k, s in sides.items()}}
    print(json.dumps(meta), flush=True)

    ok, gate = canary_gate(out)
    progress(f"canary gate {gate}")
    if not ok:
        print(json.dumps({"holdout": "canary gate failed", **gate}), flush=True)
        return 4
    meta["canary_gate"] = gate
    score_fn = prepare_code(sides, pin, out)

    def cfg(source: str, sub: str, side: dict | None = None) -> dict:
        return {"source": source, "boards_root": str(out / "boards"), "out": str(out / "runs" / sub), "pin": pin, "hidden_budget": True,
                "cmd": (side or {}).get("cmd"), "placer_cap_s": cap, "placer_tree": (side or {}).get("tree")}

    # filters a, b, c: convert and screen, no routing
    with pool(a.jobs) as ex:
        recs = list(ex.map(lambda b: screen(b, out / "boards" / b.name), boards))
    write_rows(out / "screen.jsonl", recs)
    static = [r for r in recs if r["ok"]]
    progress(f"converted and screened {len(recs)} boards, {len(static)} reach the keep rule, "
             f"{time.monotonic() - t_start:.0f} s")
    necks = H.neck_boards(out / "boards" / r["board"] for r in static)
    if necks:  # form C: a hidden board has no neck file; stop before anything is routed
        print(json.dumps({"holdout": "width form C broken", "neck_files": necks}), flush=True)
        return H.WIDTH_FORM_EXIT

    # filter d: the keep rule (P0 of the human placement, then the pin on it, at most twice)
    def filt(rec: dict):
        kept, rows = keep_rule(lambda n: board_row(rec["board"], cfg("reference", f"filter{n}"), score_fn))
        return rec, kept, rows

    with pool(a.jobs) as ex:
        filtered = list(ex.map(filt, static))
    write_rows(out / "rows-filter.jsonl", [{**r, "run": i + 1, "kept": k} for _, k, rs in filtered
                                           for i, r in enumerate(rs)])
    passed = [r for r, k, _ in filtered if k]
    kept = one_per_repository(passed)  # filter e
    ids = order([r["board"] for r in kept], a.keep)
    filters = {"screened": len(recs), "dropped_by_screen": dict(Counter(r["why"] for r in recs if not r["ok"])),
               "keep_rule": {"scored": len(static), "routed_twice": sum(len(rs) > 1 for _, _, rs in filtered),
                             "kept": len(passed), "one_of_two": sum(k and len(rs) > 1 for _, k, rs in filtered)},
               "same_repository_dropped": len(passed) - len(kept), "beyond_keep": len(kept) - len(ids),
               "scored": len(ids)}
    progress(f"keep rule done: {len(ids)} boards to score, {time.monotonic() - t_start:.0f} s")
    if not ids:
        summary = {"holdout": "no board kept", "wall_s": round(time.monotonic() - t_start, 1), "filters": filters}
        (out / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary}, indent=1))
        print(json.dumps(summary), flush=True)
        return 5

    # the two sides on the kept boards, a board's two runs back to back, A/B and B/A alternately
    tasks = [(s, b) for i, b in enumerate(ids) for s in (SIDES if i % 2 == 0 else SIDES[::-1])]
    rows: dict[str, list[dict]] = {s: [] for s in SIDES}
    with pool(a.jobs) as ex:
        results = ex.map(lambda t: (t[0], board_row(t[1], cfg(sides[t[0]]["source"], t[0], sides[t[0]]), score_fn)),
                         tasks)
        for done, (s, row) in enumerate(results, 1):
            rows[s].append(row)
            if done % max(1, len(tasks) // 10) == 0 or done == len(tasks):
                progress(f"{done}/{len(tasks)} runs scored, {time.monotonic() - t_start:.0f} s")
    for s in SIDES:
        rows[s].sort(key=lambda r: r["board"])
        write_rows(out / f"rows-{s}.jsonl", rows[s])

    exc = {s: {r["board"] for r in rows[s] if r.get("harness_exception")} for s in SIDES}
    one_sided = exc["candidate"] ^ exc["reference"]
    # the stand-in's totals come second: tools/holdout shows the first 240 characters of a plumbing's lines
    form = H.width_form(rows, H.neck_boards(out / "boards" / b for b in ids))
    summary = {"holdout": "summary", "uv_standin": uv_totals(uv_log), "width_form": form,
               "wall_s": round(time.monotonic() - t_start, 1), "filters": filters,
               "harness_exceptions": {s: len(exc[s]) for s in SIDES}, **{s: side_counts(rows[s]) for s in SIDES}}
    (out / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary, "verdict": H.verdict(rows)},
                                                 indent=1))
    print(json.dumps(summary), flush=True)
    if not form["ok"]:
        progress("width form C broken (a neck file, the neck check on, or a limit other than 1B): no verdict")
        return H.WIDTH_FORM_EXIT
    if one_sided:
        progress(f"harness exceptions on one side only ({len(one_sided)} boards): no verdict")
        return 3
    print(json.dumps(H.verdict(rows)), flush=True)
    return 0


if __name__ == "__main__":
    _reexec_in_venv()
    sys.exit(main())
