#!/usr/bin/env python3
"""Re-score stored (input board, routed board) pairs with eval.metrics.tiers() of this tree (pcb-1w2).

NOT A RESULT: nothing is published; no file under eval/, runs/eval/ or scoreboard/reports/ is written. KiCad DRC
only, no routing. A pair is scored the way eval/run_suite.py:118 scores a row,
metrics.tiers(input, routed, runtime_s=<the row's>, reference=<the suite case's reference>), on a COPY of the
routed board (and its .kicad_pro/.kicad_dru) under <out>/<name>/; stored boards are only read (sha256 before
and after). The detail is cut to run_suite.DETAIL_KEYS as a stored row's is; the uncut dict is tiers-full.json.

  uv run python scoreboard/tools/tiers_rescore.py --prune-cases          (pcb-bmg's 10 cases, expects e6 / 200)
  uv run python scoreboard/tools/tiers_rescore.py --run <run id> [--suite dev-v2] [--boards a,b] --out <dir>
  uv run python scoreboard/tools/tiers_rescore.py --pairs pairs.json --out <dir>
pairs.json: [{"name", "input", "routed", "reference"?, "runtime_s"?, "stored"?: <the stored row's tiers dict>}]
A pair whose input or routed board declares a net with an unquoted name is refused before tiers() and
reads not_scored (R23 (i), REVIEW c20261014-145507).
--expect-evaluator / --expect-cap: stop before the first case if metrics.EVALUATOR / MAX_PRUNE_ROUNDS differ.
One process per pair, at most 4 at a time, each on 4 of the CPUs 8-15,24-31 (os.sched_setaffinity).
Output: <out>/table.json, <out>/summary.md (at most 15 lines), <out>/<name>/{pair,tiers-full}.json, child.log.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import queue
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SLOTS = [[8, 9, 10, 11], [12, 13, 14, 15], [24, 25, 26, 27], [28, 29, 30, 31]]
T_START, DEADLINE_S = time.monotonic(), 550.0
FIELDS = (("T0", "T0_integrity_ok"), ("T1", "T1_shorts"), ("T2", "T2_legal_completion"), ("T3", "T3_drc_errors"),
          ("rounds", "prune_rounds"), ("deleted", "deleted_copper"), ("error", "error"))
IN_DETAIL = {"prune_rounds", "deleted_copper", "error"}
REPLAY_KEYS = ("T1", "T2", "T3", "rounds", "deleted")
SKIP = {"evaluator", "input", "routed", "T5_runtime_s", "detail", "drc_runtime_s"}  # not in other_diffs
PRUNE_OUT = ROOT / "runs/referee/e6-release/tiers-rescore"
REPLAY = ROOT / "runs/referee/e6-release/replay-detail.json"
# written before the run (bead pcb-1w2; RFC prune-cap lines 87-90; T3 from the replay): a prediction, not a target
EXPECTED = {"E1": {"rounds": 32, "T1": 0, "T2": 0.9281, "T3": 145}, "E2": {"rounds": 69, "T1": 0, "T2": 0.8554, "T3": 15},
            "E3": {"rounds": 46, "T1": 0, "T2": 0.9630, "T3": 7}}
PRUNE_ORDER = ["E2", "S2", "E3", "E1", "S5", "S3", "S6", "S4", "S7", "S1"]  # longest first


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pick(t: dict | None) -> dict:
    d = (t or {}).get("detail") or {}
    return {a: (d.get(b) if b in IN_DETAIL else (t or {}).get(b)) for a, b in FIELDS}


def eq(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and abs(a - b) < 1e-9
    return a == b


def other_diffs(new: dict | None, old: dict | None):
    """Keys of the cut row, beyond FIELDS' own, whose values differ (None when a side is missing)."""
    if not new or not old:
        return None
    out = [k for k in sorted(set(new) | set(old)) if k not in SKIP and new.get(k) != old.get(k)]
    nd, od = new.get("detail") or {}, old.get("detail") or {}
    return out + ["detail." + k for k in sorted(set(nd) | set(od)) if k not in SKIP and nd.get(k) != od.get(k)]


def unquoted_nets(path) -> list[str]:
    """Net declarations whose name is not quoted: eval.widths.netmap (quoted and unquoted names) minus
    eval.geom.netmap (quoted names only), by net number. geom reads such a net as "<netcode N>", so the width
    checks would read Default's width for it (R23 (i), REVIEW c20261014-145507; the 658 of S5)."""
    from eval import geom, sexpr, widths
    tree = sexpr.parse_file(path)
    quoted = geom.netmap(tree)
    return sorted(name for num, name in widths.netmap(tree).items() if num not in quoted)


def refuse_unquoted(p: dict) -> str | None:
    """The reason a pair is not scored, or None: R23 (i) refuses, before tiers(), an input or routed board whose
    net declarations include an unquoted name."""
    for side in ("input", "routed"):
        bad = unquoted_nets(p[side])
        if bad:
            return (f"refused before tiers() (R23 (i)): the {side} board {p[side]} declares {len(bad)} net(s) with "
                    f"an unquoted name ({', '.join(bad[:5])}); a scored board must quote every net name")
    return None


def load(tag: str) -> dict:
    return {"tag": tag, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "uptime": subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip(),
            "pressure_cpu": Path("/proc/pressure/cpu").read_text().strip().splitlines()}


def child(pair_file: str, cores: str) -> None:
    os.sched_setaffinity(0, {int(x) for x in cores.split(",")})
    os.chdir(ROOT)
    from eval import metrics, run_suite
    p, wd = json.loads(Path(pair_file).read_text()), Path(pair_file).parent
    inp, rtd, ref = Path(p["input"]), Path(p["routed"]), p.get("reference")
    out = {"name": p["name"], "evaluator": metrics.EVALUATOR, "cap": metrics.MAX_PRUNE_ROUNDS, "cores": cores,
           "input_sha256": sha(inp), "routed_sha256": sha(rtd)}
    why = refuse_unquoted(p)
    if why:
        out["not_scored"] = why
    elif ref is not None and not Path(ref).exists():
        out["not_scored"] = f"reference missing: {ref}"
    else:
        cp = wd / "routed.kicad_pcb"
        shutil.copyfile(rtd, cp)
        for ext in run_suite.PROJECT_EXTS:  # run_suite.py:113-115: the candidate's own file, else the input's
            for src in (rtd.with_suffix(ext), inp.with_suffix(ext)):
                if src.exists():
                    shutil.copyfile(src, cp.with_suffix(ext))
                    break
        t0 = time.monotonic()
        t = metrics.tiers(inp, cp, runtime_s=p.get("runtime_s"), reference=ref)
        out["tiers_s"] = round(time.monotonic() - t0, 1)
        (wd / "tiers-full.json").write_text(json.dumps(t, indent=1))
        t["detail"] = {k: t["detail"][k] for k in run_suite.DETAIL_KEYS if k in t["detail"]}  # run_suite.py:119
        out.update({"tiers": t, "routed_sha256_after": sha(rtd), "input_sha256_after": sha(inp)})
    print(json.dumps(out))


def pairs_from_run(run: str, suite: str, boards=None, name=None) -> list[dict]:
    from eval.suites import build
    cases = {c["id"]: c for c in build.load(suite)["boards"]}
    base, out = ROOT / "runs/eval" / run / suite, []
    for line in (base / "results.jsonl").read_text().splitlines():
        row = json.loads(line)
        if boards and row["board"] not in boards:
            continue
        d = base / row["board"] / f"s{row.get('seed', 0)}"
        # the case's reference as build.materialize gives it to run_suite (eval/suites/build.py:138-145): the
        # manifest holds a flag, the case a path or None (dev-v2: None on all 56, so no copy check)
        ref = ROOT / "runs/suites" / suite / row["board"] / "reference.kicad_pcb"
        out.append({"name": name or row["board"], "run": run, "suite": suite, "board": row["board"],
                    "run_folder": str(d.relative_to(ROOT)), "input": str(d / "input.kicad_pcb"),
                    "routed": str(d / "routed.kicad_pcb"),
                    "reference": str(ref) if cases[row["board"]].get("reference", True) else None,
                    "runtime_s": row.get("runtime_s"), "stored": row.get("tiers"),
                    "stored_sha256": {"input": row.get("input_sha256"), "routed": row.get("routed_sha256")}})
    return out


def prune_pairs() -> list[dict]:
    spec = importlib.util.spec_from_file_location("prune_replay", ROOT / "scoreboard/tools/prune_replay.py")
    pr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pr)
    replay = json.loads(REPLAY.read_text())
    assert sorted(PRUNE_ORDER) == sorted(pr.CASES)
    out = []
    for case in PRUNE_ORDER:
        run, board, kind = pr.CASES[case]
        (p,) = pairs_from_run(run, "dev-v2", {board}, name=case)
        p.update({"kind": kind, "replay": {k: (replay[case].get("replay") or {}).get(k) for k in REPLAY_KEYS},
                  "expected": EXPECTED.get(case)})
        out.append(p)
    return out


def score(pairs: list[dict], out: Path) -> dict:
    slots: queue.Queue = queue.Queue()
    for s in SLOTS:
        slots.put(s)

    def one(p: dict) -> dict:
        wd = out / p["name"]
        wd.mkdir(parents=True, exist_ok=True)
        (wd / "pair.json").write_text(json.dumps(p, indent=1))
        cores, left = slots.get(), DEADLINE_S - (time.monotonic() - T_START)
        try:
            if left < 20:
                return {"name": p["name"], "not_scored": "deadline"}
            with (wd / "child.log").open("w") as fh:
                try:
                    code = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--one", str(wd / "pair.json"),
                                           "--cores", ",".join(map(str, cores))], cwd=ROOT, stdout=fh,
                                          stderr=subprocess.STDOUT, timeout=left).returncode
                except subprocess.TimeoutExpired:
                    code = "timeout"
        finally:
            slots.put(cores)
        got = {}
        for x in reversed((wd / "child.log").read_text(errors="replace").splitlines()):
            if x.startswith('{"name"'):
                got = json.loads(x)
                break
        return got | {"name": p["name"], "exit": code}

    with ThreadPoolExecutor(max_workers=4) as ex:
        return {g["name"]: g for g in ex.map(one, pairs)}


def table(pairs: list[dict], got: dict) -> list[dict]:
    rows = []
    for p in sorted(pairs, key=lambda q: q["name"]):
        c = got[p["name"]]
        new, old, rep, exp = pick(c.get("tiers")), pick(p.get("stored")), p.get("replay"), p.get("expected")
        st = p.get("stored_sha256") or {}
        row = {"name": p["name"], "kind": p.get("kind"), "run": p.get("run"), "board": p.get("board"),
               "run_folder": p.get("run_folder"), "exit": c.get("exit"), "not_scored": c.get("not_scored"),
               "evaluator": c.get("evaluator"), "cap": c.get("cap"), "tiers_s": c.get("tiers_s"),
               "stored_evaluator": (p.get("stored") or {}).get("evaluator"), "stored": old, "tiers_now": new,
               "replay": rep, "equal_stored": {a: eq(new[a], old[a]) for a, _ in FIELDS} if p.get("stored") else None,
               "equal_replay": {a: eq(new[a], rep[a]) for a in REPLAY_KEYS} if rep else None,
               "other_diffs_vs_stored": other_diffs(c.get("tiers"), p.get("stored")),
               "sha_ok": {"input_is_row": c.get("input_sha256") == st.get("input"),
                          "routed_is_row": c.get("routed_sha256") == st.get("routed"),
                          "stored_unchanged_after": c.get("routed_sha256") == c.get("routed_sha256_after")
                          and c.get("input_sha256") == c.get("input_sha256_after")}}
        if exp:
            row["expected"] = exp
            row["as_expected"] = {k: eq(round(new[k], 4) if k == "T2" and new[k] is not None else new[k], v)
                                  for k, v in exp.items()} | {"no_error": new["error"] is None}
        rows.append(row)
    return rows


def summary(rows: list[dict], head: dict, loads: list[dict], wall: float) -> tuple[list[str], dict]:
    sc = [r for r in rows if r["kind"] == "scored" or (r["kind"] is None and r["equal_stored"])]
    er = [r for r in rows if r["kind"] == "error"]
    s_eq = sum(bool(r["equal_stored"]) and all(r["equal_stored"].values()) for r in sc)
    s_whole = sum(r["other_diffs_vs_stored"] == [] for r in sc)
    rep = [r for r in rows if r["equal_replay"]]
    rep_eq = sum(all(r["equal_replay"].values()) for r in rep)
    diffs = [f"{r['name']}.{k}: now {r['tiers_now'][k]} stored {r['stored'][k]}" for r in sc
             for k, v in (r["equal_stored"] or {}).items() if not v]
    diffs += [f"{r['name']}.{k}: now {r['tiers_now'][k]} expected {r['expected'][k]}" for r in er
              for k, v in r.get("as_expected", {}).items() if not v and k in r["expected"]]
    diffs += [f"{r['name']}.{k}: now {r['tiers_now'][k]} replay {r['replay'][k]}" for r in rep
              for k, v in r["equal_replay"].items() if not v]
    diffs += [f"{r['name']} other keys: {','.join(r['other_diffs_vs_stored'])}" for r in sc if r["other_diffs_vs_stored"]]
    diffs += [f"{r['name']} not scored: {r['not_scored'] or r['exit']}" for r in rows if r["not_scored"] or r["exit"] != 0]
    e_txt = [f"{r['name']} {r['tiers_now']['rounds']} / {r['tiers_now']['T2'] if r['tiers_now']['T2'] is None else round(r['tiers_now']['T2'], 4)}"
             f" (T0 {r['tiers_now']['T0']}, T1 {r['tiers_now']['T1']}, T3 {r['tiers_now']['T3']}, deleted {r['tiers_now']['deleted']},"
             f" error {r['tiers_now']['error']}; as expected {'yes' if all(r.get('as_expected', {0: False}).values()) else 'NO'})"
             for r in er]
    sha_n = sum(all(r["sha_ok"].values()) for r in rows)
    js = {"evaluator": head["evaluator"], "cap": head["cap"], "rows": len(rows), "scored_equal": f"{s_eq} of {len(sc)}",
          "scored_whole_row_equal": f"{s_whole} of {len(sc)}", "error_rows": e_txt,
          "equal_replay": f"{rep_eq} of {len(rep)}", "sha_ok": f"{sha_n} of {len(rows)}", "differences": diffs,
          "wall_s": wall}
    lines = [f"# tiers() rescore of stored boards ({head['what']}): not a result, nothing published",
             f"evaluator {head['evaluator']}, MAX_PRUNE_ROUNDS {head['cap']}, HEAD {head['head'][:7]}, "
             f"`git status --short eval/` {'empty' if not head['eval_status'] else 'NOT EMPTY'}; {len(rows)} rows, "
             f"wall {wall} s, 4 processes at most on CPUs 8-15,24-31.",
             f"Scored rows equal to their stored row on T0, T1, T2, T3, prune rounds, deleted copper, error: {s_eq} of "
             f"{len(sc)}; every other key of the cut row equal too: {s_whole} of {len(sc)} (not compared: evaluator, "
             f"paths, runtimes)."]
    lines += [f"Error row under the stored release, now: {x}." for x in e_txt]
    lines += [f"tiers() equal to the replay (T1, T2, T3, rounds, deleted): {rep_eq} of {len(rep)}.",
              f"Stored input and routed sha256 equal the row's and unchanged after: {sha_n} of {len(rows)}.",
              "Differences: " + ("; ".join(diffs) if diffs else "none") + "."]
    lines += [f"Load {x['tag']} ({x['time']}): {x['uptime'].split('load average:')[-1].strip()}; "
              f"{x['pressure_cpu'][0]}." for x in loads]
    return lines[:15], js


def main() -> None:
    ap = argparse.ArgumentParser()
    for flag in ("--one", "--cores", "--pairs", "--run", "--boards", "--out", "--expect-evaluator"):
        ap.add_argument(flag)
    ap.add_argument("--suite", default="dev-v2")
    ap.add_argument("--prune-cases", action="store_true")
    ap.add_argument("--expect-cap", type=int)
    a = ap.parse_args()
    if a.one:
        child(a.one, a.cores)
        return
    os.chdir(ROOT)
    builder = {c for s in SLOTS for c in s}
    os.sched_setaffinity(0, builder)
    assert set(os.sched_getaffinity(0)) == builder
    from eval import metrics
    if a.prune_cases:
        pairs, out, what = prune_pairs(), Path(a.out or PRUNE_OUT), "the 10 prune-replay cases, pcb-1w2"
        a.expect_evaluator, a.expect_cap = a.expect_evaluator or "e6", a.expect_cap or 200
    elif a.run:
        pairs, what = pairs_from_run(a.run, a.suite, set(a.boards.split(",")) if a.boards else None), f"{a.run} {a.suite}"
        out = Path(a.out)
    else:
        pairs, out, what = json.loads(Path(a.pairs).read_text()), Path(a.out), a.pairs
    git = lambda *c: subprocess.run(["git", *c], cwd=ROOT, capture_output=True, text=True).stdout.strip()  # noqa: E731
    head = {"what": what, "evaluator": metrics.EVALUATOR, "cap": metrics.MAX_PRUNE_ROUNDS, "head": git("rev-parse", "HEAD"),
            "eval_status": git("status", "--short", "eval/"), "releases_tail": (ROOT / "eval/RELEASES").read_text().splitlines()[-1]}
    if (a.expect_evaluator and head["evaluator"] != a.expect_evaluator) or (a.expect_cap and head["cap"] != a.expect_cap):
        print(json.dumps({"stopped": "evaluator or cap is not the expected one", **head}))
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    loads, t0 = [load("before the first case")], time.monotonic()
    got = score(pairs, out)
    wall = round(time.monotonic() - t0, 1)
    loads.append(load("after the last case"))
    rows = table(pairs, got)
    bad = [r["name"] for r in rows if r["evaluator"] != head["evaluator"] or r["cap"] != head["cap"]]
    lines, js = summary(rows, head, loads, wall)
    (out / "table.json").write_text(json.dumps({"head": head, "load": loads, "wall_s": wall, "summary": js,
                                                "child_evaluator_differs": bad, "rows": rows}, indent=1))
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    js = js | {"differences": js["differences"][:8], "n_differences": len(js["differences"])}  # all: table.json
    print(json.dumps(js | {"child_evaluator_differs": bad, "load": [x["uptime"][-45:] for x in loads],
                           "out": str(out.relative_to(ROOT)) if out.is_absolute() else str(out)}))
    sys.exit(1 if any(r["not_scored"] or r["exit"] != 0 for r in rows) else 0)


if __name__ == "__main__":
    main()
