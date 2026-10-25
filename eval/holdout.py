"""The hidden test's runner for tools/holdout (program.md, "The hidden test"; eval/PROTOCOL.md §10).

tools/holdout starts it in a sandbox of its own (no network, the repository and home read-only) with
  PCB_HOLDOUT      one folder per board: unrouted.kicad_pcb (KiCad 5 or older), unrouted.dsn, metadata.normalized.json
  PCB_HOLDOUT_OUT  an empty, writable folder (TMPDIR is inside it); this script writes nothing anywhere else
It runs a candidate and a reference on every board with the harness's own settings and prints, as its last line:
  {"boards": N, "candidate": {"mean_t2": x, "t0t1": k}, "reference": {"mean_t2": y, "t0t1": m}}

Usage, from the repo root, as plain commands (plumbing first; never a redirect, cd, pipe or $(...) around it):
  tools/holdout plumbing NAME --need not-worse python3 eval/holdout.py \
      --candidate router/candidates/fr-keepout.json@6263c98 --reference router/candidates/fr-keepout.json@20c48ec
  options: --budget S (default: the dev suite's wall_s_per_board), --jobs J (default 4), --seed N (default 0)

1. Code. Each side is <spec path>@<commit> (default commit HEAD). Its code tree is rebuilt under
   PCB_HOLDOUT_OUT/trees/: router/ at that commit and eval/ at HEAD (the release evaluator, as
   scoreboard/tools/score_release.py runs a candidate), plus tools -> the repository's tools/. A command that starts
   with "uv run python", "python" or "python3" runs under the repository's .venv interpreter (no uv, no network).
2. Boards. Every PCB_HOLDOUT/*/unrouted.kicad_pcb is copied and saved twice with pcbnew 9.0.8 (eval.kicad_py
   resave), as data/manifests/dev-v2 was built: the first save keeps KiCad 4/5 layer names, and kicad-cli 9.0.8
   has no `pcb upgrade`. The second save writes the project rules (.kicad_pro). Then (h3, the human's answer A to
   comms/rfc/2026-10-15-holdout-clean-rule.md) the board gets its e9 rule set with the suites' own calls
   (rule_set()): rulesets.designer_sets of the hidden unrouted.kicad_pcb, rulesets.make -> input.kicad_pro (replaced),
   input.kicad_dru, input.rules.json; rulesets.designer_list on a copy of the prepared board -> input.designer.json;
   and, since a hidden case has no designer's routed board, input.required.json from the board's own nets
   (own_nets_list(): every pad of a net in one group). A board whose preparation or rule-set step fails scores as an
   error for both sides (a tie).
3. Gate: the canary gate (PROTOCOL §3) runs first, in this sandbox; if it fails the script exits 4 (no verdict).
   Routing and scoring: eval.run_suite.run_one for each board and side (fresh copy of the input and project files,
   wall-clock limit = budget, process group killed at the limit, eval.metrics.tiers against the prepared input, no
   reference copper). A board's two runs are queued back to back, A/B and B/A alternately, J tasks at a time, on the
   referee cores (0-7,16-23 when available). Timeouts, non-zero exits and missing outputs score as errors.
4. Verdict, with the harness's functions: mean_t2 = compare.aggregate mean_T2 (T2 None counts 0) over all N boards;
   t0t1 = boards whose compare.board_value has T0 false (integrity failure, error or copy) or T1 > 0.
   An exception in the harness itself on one side of a board aborts the run (exit 3; tools/holdout then answers
   error, which doesn't count); on both sides of a board it scores as an error for both.
5. Width form e9 (h3; e8's form C before it): a hidden board is held to its rule set's widths (track_width_limit
   "rule set") with the neck check off (no neck file). The summary line carries width_form (width_form()): rows,
   rows scored, rows with neck_check false, rows with limit "rule set". A prepared board with a neck file, or a
   scored row with the neck check on or another limit, ends the run with exit 6 before the verdict line
   (tools/holdout answers error), never a silent pass. The summary line also gives each side's clean count (boards
   whose every row is clean_pass; display only, the verdict line is unchanged).
Per-board rows stay in PCB_HOLDOUT_OUT (rows-candidate.jsonl, rows-reference.jsonl, summary.json); stdout has a
start line, a summary line of aggregates and the verdict line. Progress goes to stderr without board names.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

if not __package__ and sys.path and Path(sys.path[0] or ".").resolve() == Path(__file__).resolve().parent:
    # Run as a script: Python put eval/ first on sys.path; put the repo root there instead, as -m does from it.
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
REFEREE_CPUS = frozenset(range(0, 8)) | frozenset(range(16, 24))
PREP_TIMEOUT_S = 300.0
SIDES = ("candidate", "reference")
# form -> the track_width_limit every scored row must read: "C" (e8: the board file's own widths; eval/holdout_place.py
# still checks this form through width_form's default), "e9" (h3: the rule set's widths, this runner; section 5)
WIDTH_FORMS = {"C": "1B", "e9": "rule set"}
WIDTH_FORM = "e9"
WIDTH_FORM_EXIT = 6


def _reexec_in_venv() -> None:
    """tools/holdout may start this with the system python3, which lacks shapely/numpy: switch to the .venv."""
    py = VENV / "bin" / "python"
    if py.exists() and Path(sys.prefix).resolve() != VENV.resolve():
        os.execv(str(py), [str(py), str(Path(__file__).resolve()), *sys.argv[1:]])


def git_bytes(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def git(*args: str) -> str:
    return git_bytes(*args).decode().strip()


def resolve(arg: str) -> dict:
    """'<spec path>@<commit>' -> {path, commit (full sha), spec (as committed), name ('<id>@v<N>' or '<id>')}."""
    path, _, commit = arg.partition("@")
    sha = git("rev-parse", "--verify", f"{commit or 'HEAD'}^{{commit}}")
    spec = json.loads(git("show", f"{sha}:{path}"))
    name = spec["id"] + (f"@v{spec['version']}" if "version" in spec else "")
    return {"arg": arg, "path": path, "commit": sha, "spec": spec, "name": name}


def _extract(sha: str, path: str, dst: Path) -> None:
    data = git_bytes("archive", "--format=tar", sha, "--", path)
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        if hasattr(tarfile, "data_filter"):
            tf.extractall(dst, filter="data")
        else:  # pragma: no cover (Python < 3.11.4)
            tf.extractall(dst)


def code_tree(router_commit: str, eval_commit: str, out: Path) -> Path:
    """router/ at router_commit + eval/ at eval_commit + tools -> repo tools/, built once per pair."""
    t = out / "trees" / f"{router_commit[:12]}-{eval_commit[:12]}"
    if not t.exists():
        tmp = t.with_name(t.name + ".part")
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        _extract(router_commit, "router", tmp)
        _extract(eval_commit, "eval", tmp)
        (tmp / "tools").symlink_to(ROOT / "tools")
        tmp.rename(t)
    return t


def command(cmd: list[str], py: str) -> list[str]:
    """Run Python commands under this interpreter: tools/holdout's sandbox has no network for uv."""
    c = [str(x) for x in cmd]
    if c[:3] == ["uv", "run", "python"]:
        return [py, *c[3:]]
    if c[:1] in (["python"], ["python3"]):
        return [py, *c[1:]]
    return c


def pin_cores() -> list[int]:
    try:
        want = REFEREE_CPUS & os.sched_getaffinity(0)
        if want:
            os.sched_setaffinity(0, want)
        return sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        return []


def prepare(src: Path, d: Path) -> tuple[Path | None, str | None]:
    """Copy src/unrouted.kicad_pcb and save it twice with pcbnew 9.0.8 -> d/input.kicad_pcb (+ .kicad_pro)."""
    from eval import kicad_py

    if d.exists():
        shutil.rmtree(d)
    raw, one, inp = d / "raw" / "board.kicad_pcb", d / "pass1" / "board.kicad_pcb", d / "input.kicad_pcb"
    raw.parent.mkdir(parents=True)
    one.parent.mkdir(parents=True)
    shutil.copyfile(src / "unrouted.kicad_pcb", raw)
    try:
        kicad_py.run("resave", raw, one, timeout=PREP_TIMEOUT_S)
        kicad_py.run("resave", one, inp, timeout=PREP_TIMEOUT_S)
    except Exception as e:  # noqa: BLE001 - any failure here is a prep failure, scored the same for both sides
        return None, f"{type(e).__name__}: {e}"[:300]
    inp.with_suffix(".kicad_prl").unlink(missing_ok=True)
    if not inp.exists():
        return None, "no board after resave"
    try:
        rule_set(src, d)
    except Exception as e:  # noqa: BLE001 - a rule-set failure is a prep failure too (h3), the same for both sides
        return None, f"rule set: {type(e).__name__}: {e}"[:300]
    return inp, None


def own_nets_list(inp: Path) -> dict:
    """h3 (3): a hidden board's required list from its own nets (a hidden case has no designer's routed board):
    every pad of a net in one group, keyed and shaped as eval.connectivity.designer_list writes a suite board's
    (connectivity.required_of reads it; counts: designer_open 0, ambiguous 0). A pad key on two nets raises, as on
    a suite board."""
    from eval import connectivity

    s = connectivity.clusters(inp)
    net_of: dict[str, str] = {}
    for p in s["pads"]:  # copies of one pad (same footprint, number, spot) on one net are one pad
        if p["net"] and net_of.setdefault(p["key"], p["net"]) != p["net"]:
            raise connectivity.ConnError(f"{inp.name}: pad key {p['key']} on two nets")
    by_net: dict[str, set] = {}
    for k, n in net_of.items():
        by_net.setdefault(n, set()).add(k)
    groups = [sorted(by_net[n]) for n in sorted(by_net) if len(by_net[n]) > 1]
    need = sum(len(g) - 1 for g in groups)
    return {"version": 1, "board": inp.parent.name, "source": "the board's own nets (h3)", "kicad": s["kicad"],
            "key": "footprint uuid|reference|pad number|frame position x,y um (suite board)",
            "counts": {"pads_minus_1": need, "required_all": need, "designer_open": 0, "required_suite_nets": need,
                       "designer_pads_ambiguous": 0},
            "check": s["check"], "groups": groups}


def rule_set(src: Path, d: Path) -> dict:
    """h3 (1)-(3): the e9 rule-set files of the prepared board d/input.kicad_pcb, written beside it with the calls
    eval.rulesets.build_one makes for a suite board: the designer's own rule keys from the hidden unrouted file,
    the rule set, the designer list from a copy of the prepared (placed, unrouted) board; then the required list."""
    from eval import connectivity, rulesets

    inp = d / "input.kicad_pcb"
    own = rulesets.designer_sets(src / "unrouted.kicad_pcb")  # R1: only what the designer's file sets is its own
    pro, dru, rec = rulesets.make(inp, inp.with_suffix(".kicad_pro"), own)
    (d / rulesets.PRO).write_text(json.dumps(pro, indent=2) + "\n")
    (d / rulesets.DRU).write_text(dru)
    ref = d / "designer" / "reference.kicad_pcb"
    ref.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(inp, ref)
    des = rulesets.designer_list(ref, d)
    rec = {"id": d.name, **rec, "designer_by_type": des["by_type"], "designer_capped": des["capped_types"]}
    (d / rulesets.REC).write_text(json.dumps(rec, indent=1) + "\n")
    (d / rulesets.DES).write_text(json.dumps(des, indent=1) + "\n")
    req = own_nets_list(inp)
    (d / ("input" + connectivity.REQUIRED_SUFFIX)).write_text(json.dumps(req, indent=0) + "\n")
    return {"band": rec.get("band"), "required": req["counts"]["required_suite_nets"],
            "designer_errors": sum(des["by_type"].values())}


def case_budget(case: dict, given, default: float) -> float:
    """e13: with no --budget, a board's own time from its required connections (eval.budget), computed inside the run."""
    from eval import budget as _b

    if given or not _b.live():
        return default
    return _b.for_input(case["input"])["route_s"]


def run_task(spec: dict, case: dict, seed: int, budget_s: float, root: Path) -> dict:
    from eval import run_suite

    try:
        return run_suite.run_one(spec, case, seed, budget_s, root)
    except Exception as e:  # noqa: BLE001 - recorded, and decided on in main()
        return {"board": case["id"], "seed": seed, "status": "harness-exception",
                "harness_exception": traceback.format_exc()[-1500:],
                "tiers": run_suite.error_row(f"harness exception: {type(e).__name__}: {e}"[:300])}


def side_stats(rows: list[dict]) -> dict:
    """The verdict numbers for one side: mean_t2 over all boards, t0t1 = boards with T0 false or T1 > 0."""
    from eval import compare

    bv = [compare.board_value(rs) for rs in compare.group_rows(rows).values()]
    agg = compare.aggregate(rows)
    return {"mean_t2": round(agg["mean_T2"], 6) if agg["mean_T2"] is not None else 0.0,
            "t0t1": sum(1 for v in bv if not v["T0"] or (v["T1"] or 0) > 0)}


def side_summary(rows: list[dict]) -> dict:
    from eval import compare

    agg = compare.aggregate(rows)
    return {"clean": clean_count(rows), "errors": sum(1 for r in rows if r.get("status") != "ok"),
            "timeouts": sum(1 for r in rows if r.get("status") == "timeout"),
            "T0_failures": agg["T0_failures"], "total_T1": agg["total_T1"],
            "clean_pass_rate": None if agg["clean_pass_rate"] is None else round(agg["clean_pass_rate"], 4),
            "mean_T3": None if agg["mean_T3"] is None else round(agg["mean_T3"], 3),
            "runtime_s": round(sum(r.get("runtime_s") or 0 for r in rows), 1)}


def clean_count(rows: list[dict]) -> int:
    """h3 (5): boards whose every row reads clean_pass true (the clean rule; display only)."""
    by: dict[str, list[bool]] = {}
    for r in rows:
        by.setdefault(r["board"], []).append((r.get("tiers") or {}).get("clean_pass") is True)
    return sum(1 for v in by.values() if v and all(v))


def verdict(rows: dict[str, list[dict]]) -> dict:
    n = len({r["board"] for r in rows["candidate"]})
    return {"boards": n, **{s: side_stats(rows[s]) for s in SIDES}}


def neck_boards(dirs) -> int:
    """How many of the scored board folders hold a neck file (eval.widths.NECKS_SUFFIX). Under form e9: none."""
    from eval.widths import NECKS_SUFFIX

    return sum(1 for d in dirs if any(Path(d).glob("*" + NECKS_SUFFIX)))


def width_form(rows: dict[str, list[dict]], neck_files: int = 0, form: str = "C") -> dict:
    """Section 5 of the module text on both sides' rows: a row is scored when tiers() reached the width checks
    (its detail keeps track_width_limit or neck_check); ok only when every scored row reads neck_check false and
    the form's limit (WIDTH_FORMS) and no board folder held a neck file. main() asks for form e9; the default stays
    form C for eval/holdout_place.py (h2), whose boards get no rule set."""
    limit, key = WIDTH_FORMS[form], "limit_1B" if form == "C" else "limit_rule_set"
    det = [((r.get("tiers") or {}).get("detail") or {}) for s in SIDES for r in rows.get(s, [])]
    scored = [d for d in det if "track_width_limit" in d or "neck_check" in d]
    f = {"form": form, "rows": len(det), "scored": len(scored),
         "neck_check_false": sum(1 for d in scored if d.get("neck_check") is False),
         key: sum(1 for d in scored if d.get("track_width_limit") == limit), "neck_files": neck_files}
    f["ok"] = neck_files == 0 and f["neck_check_false"] == f[key] == len(scored)
    return f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The hidden test's runner for tools/holdout (eval/PROTOCOL.md §10)")
    ap.add_argument("--candidate", required=True, help="<spec path>@<commit>")
    ap.add_argument("--reference", required=True, help="<spec path>@<commit>")
    ap.add_argument("--budget", type=float, default=None, help="wall-clock seconds per board and side")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    try:
        hold, out = Path(os.environ["PCB_HOLDOUT"]), Path(os.environ["PCB_HOLDOUT_OUT"])
    except KeyError as e:
        print(f"holdout: {e.args[0]} is not set (tools/holdout sets it)", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    boards = sorted(p.parent for p in hold.glob("*/unrouted.kicad_pcb"))
    if not boards:
        print(f"holdout: no */unrouted.kicad_pcb under {hold}", file=sys.stderr)
        return 2
    from eval import metrics

    t_start = time.monotonic()
    cpus = pin_cores()
    head = git("rev-parse", "HEAD")
    budget = a.budget or float(json.loads((ROOT / "eval/suites/dev.json").read_text())["budget"]["wall_s_per_board"])
    sides = {"candidate": resolve(a.candidate), "reference": resolve(a.reference)}
    for s in sides.values():
        s["tree"] = code_tree(s["commit"], head, out)
        s["run_spec"] = {"id": s["name"], "command": command(s["spec"]["command"], sys.executable),
                         "cwd": str(s["tree"])}
    meta = {"holdout": "start", "boards": len(boards), "budget_s": budget, "jobs": a.jobs, "seed": a.seed,
            "cpus": len(cpus), "evaluator": metrics.EVALUATOR, "eval_commit": head[:12],
            **{k: f"{s['name']} {s['commit'][:7]}" for k, s in sides.items()}}
    print(json.dumps(meta), flush=True)

    from eval import run_canaries

    g = run_canaries.run(out / "canaries")  # PROTOCOL §3, in this sandbox, before anything is scored
    gate = {k: g.get(k) for k in ("total", "flagged", "false_positives")}
    print(f"[holdout] canary gate {gate}", file=sys.stderr, flush=True)
    if g.get("flagged") != g.get("total") or g.get("false_positives") or (g.get("total") or 0) < 10:
        print(json.dumps({"holdout": "canary gate failed", **gate}), flush=True)
        return 4
    meta["canary_gate"] = gate

    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        preps = list(ex.map(lambda b: prepare(b, out / "boards" / b.name), boards))
    prep_failed = sum(1 for inp, _ in preps if inp is None)
    print(f"[holdout] prepared {len(boards) - prep_failed}/{len(boards)} boards", file=sys.stderr, flush=True)
    necks = neck_boards(out / "boards" / b.name for b, (inp, _) in zip(boards, preps) if inp is not None)
    if necks:  # form e9: a hidden board has no neck file; stop before anything is routed
        print(json.dumps({"holdout": "width form e9 broken", "neck_files": necks}), flush=True)
        return WIDTH_FORM_EXIT

    from eval import run_suite

    rows: dict[str, list[dict]] = {s: [] for s in SIDES}
    tasks = []
    for i, (b, (inp, err)) in enumerate(zip(boards, preps)):
        if inp is None:
            for s in SIDES:
                rows[s].append({"board": b.name, "seed": a.seed, "status": "prep-failed",
                                "tiers": run_suite.error_row(f"board preparation failed: {err}")})
            continue
        for s in (SIDES if i % 2 == 0 else SIDES[::-1]):
            # rs: run_one refuses a rule-set board without its designer and required lists (h3)
            tasks.append((s, {"id": b.name, "input": str(inp), "reference": None, "rs": True}))
    done = 0
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        futs = {ex.submit(run_task, sides[s]["run_spec"], case, a.seed, case_budget(case, a.budget, budget),
                         out / "runs" / s): s
                for s, case in tasks}
        for f in as_completed(futs):
            rows[futs[f]].append(f.result())
            done += 1
            if done % max(1, len(tasks) // 10) == 0 or done == len(tasks):
                print(f"[holdout] {done}/{len(tasks)} runs scored, {time.monotonic() - t_start:.0f} s",
                      file=sys.stderr, flush=True)
    for s in SIDES:
        rows[s].sort(key=lambda r: r["board"])
        with open(out / f"rows-{s}.jsonl", "w") as fh:
            for r in rows[s]:
                fh.write(json.dumps(r) + "\n")

    exc = {s: {r["board"] for r in rows[s] if r.get("status") == "harness-exception"} for s in SIDES}
    one_sided = exc["candidate"] ^ exc["reference"]
    form = width_form(rows, neck_boards(out / "boards" / b.name for b, (inp, _) in zip(boards, preps)
                                        if inp is not None), form=WIDTH_FORM)
    summary = {"holdout": "summary", "width_form": form, "wall_s": round(time.monotonic() - t_start, 1),
               "prep_failed": prep_failed, "harness_exceptions": {s: len(exc[s]) for s in SIDES},
               **{s: side_summary(rows[s]) for s in SIDES}}
    (out / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary, "verdict": verdict(rows)},
                                                 indent=1))
    print(json.dumps(summary), flush=True)
    if not form["ok"]:
        print("[holdout] width form e9 broken (a neck file, the neck check on, or a limit other than the rule set): "
              "no verdict", file=sys.stderr, flush=True)
        return WIDTH_FORM_EXIT
    if one_sided:
        print(f"[holdout] harness exceptions on one side only ({len(one_sided)} boards): no verdict",
              file=sys.stderr, flush=True)
        return 3
    print(json.dumps(verdict(rows)), flush=True)
    return 0


if __name__ == "__main__":
    _reexec_in_venv()
    sys.exit(main())
