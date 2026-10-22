"""pcb-932l: the tidy_gain word for a router-line version's runs of a dev suite against the line's best's runs, by the
owner's answer (A) of 2026-10-22 06:34 (comms/rfc/2026-10-21-small-board-tidiness.md): "a version that loses no clean
board and is closer to the designers on at least 2 of the chosen tidiness numbers and worse on none is kept as the new
router". The rule itself is eval.tidy.decide (evaluator e12, eval/PROTOCOL.md section 17); this tool reads stored run
folders into it. Informational until e12 is live; a clean-board gain stays a gain by the existing line_gain rule,
which this tool does not replace. Inputs come from a cfg file; a next word is a new cfg, never a copy of this tool.

RULES (step 1: 2026-10-22 ~08:50 PDT, cycle 20261022-082316-c1. Step 2, 2026-10-22 ~11:20 PDT, cycle
20261022-104849-c1: the lead's rulings of REVIEW c20261022-082316-c1 applied before e12 was staged: CHOSEN = m5, m3,
m6; m1 and m4 one-sided; the domain per size band, floors per band; the rule moved into eval.tidy):
  numbers    eval.tidy.numbers(board, c) on each row's routed board (<run>/<board>/s0/routed.kicad_pcb, sha256 = the
             row's routed_sha256); the designer's numbers, c and band = the board's frozen record in
             eval/tidy_records/<suite>.json. A row that carries detail.tidy (scored under e12) must show the same
             version numbers on every board clean in that run (else no word).
  clean      e9_tables.is_clean AND not e9_tables.censored; mean T2 = e9_tables.tally mean_T2 per run.
  word       eval.tidy.decide (see its docstring): per band, closer/worse by the median change over boards clean in
             every run on both sides against eval.tidy.FLOORS; yes iff none lost, no T0/T1 added, mean T2 down at most
             .005, some band closer on >= 2 chosen numbers, no band worse on any.
  sides      a screen = 1 candidate run, a confirm = 3; the bar = the line's best's stored runs (v37: 3 e10 runs).

Usage: tidy_gain.py CFG.json   (cfg: suite, bar [run dirs], cand [run dirs], out (path stem), optional
       bar_rows_sha256 / cand_rows_sha256 lists; writes out.json + out.md; prints one JSON line)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import censored, is_clean, manifest, read_run, tally  # noqa: E402
from eval import structure, tidy  # noqa: E402

TOOL = "scoreboard/tools/tidy_gain.py"


def records(suite: str) -> dict:
    return {b: e["record"] for b, e in json.loads((tidy.RECORDS / f"{suite}.json").read_text())["boards"].items()}


def load_run(run_dir: Path, suite: str, recs: dict, problems: list) -> tuple[dict, float, str]:
    kind, rows, _meta, rsha = read_run(run_dir)
    if kind != "dev":
        problems.append(f"{run_dir}: not a dev run (results.jsonl); this tool reads dev runs only")
        return {}, 0.0, rsha
    t = tally("dev", rows, manifest(suite))
    if t.get("problems"):
        problems += [f"{run_dir}: {p}" for p in t["problems"]]
        return {}, 0.0, rsha
    out = {}
    for r in rows:
        p = run_dir / r["board"] / "s0" / "routed.kicad_pcb"
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != r.get("routed_sha256"):
            problems.append(f"{run_dir.name} {r['board']}: routed board missing or its sha256 differs from the row")
            continue
        tr = r.get("tiers") or {}
        clean = is_clean("dev", r) and not censored("dev", r)
        nums = tidy.numbers(structure.read_board(p), float(recs[r["board"]]["c_mm"]))
        shown = ((tr.get("detail") or {}).get("tidy") or {}).get("version")
        if clean and shown is not None and shown != nums:
            problems.append(f"{run_dir.name} {r['board']}: the row's detail.tidy differs from its routed board's")
        out[r["board"]] = {"clean": clean, "t0": tr.get("T0_integrity_ok"), "t1": tr.get("T1_shorts"), "nums": nums}
    return out, t["mean_T2"], rsha


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def run(cfg: dict) -> dict:
    suite = cfg["suite"]
    recs = records(suite)
    problems: list = []
    sides = {}
    for side in ("bar", "cand"):
        runs, means, shas = [], [], []
        for d in cfg[side]:
            r, m, s = load_run(_p(d), suite, recs, problems)
            runs.append(r)
            means.append(m)
            shas.append(s)
        want = cfg.get(f"{side}_rows_sha256")
        if want is not None and want != shas:
            problems.append(f"{side}: rows sha256 {[s[:12] for s in shas]} differ from the cfg's")
        sides[side] = (runs, means, shas)
    des = {b: r["designer"] for b, r in recs.items()}
    band = {b: r["band"] for b, r in recs.items()}
    head = {"tool": TOOL, "suite": suite, "bar": cfg["bar"], "cand": cfg["cand"], "bar_rows_sha256": sides["bar"][2],
            "cand_rows_sha256": sides["cand"][2], "chosen": list(tidy.CHOSEN), "floors": tidy.FLOORS,
            "records_sha256": hashlib.sha256((tidy.RECORDS / f"{suite}.json").read_bytes()).hexdigest()}
    if problems:
        return head | {"ok": False, "problems": problems[:20]}
    res = tidy.decide(sides["bar"][0], sides["cand"][0], des, band, sides["bar"][1], sides["cand"][1])
    return head | {"ok": True, "tidy_gain": {"verdict": res["verdict"], "rule": res["rule"]}} | res


def md(o: dict) -> str:
    if not o.get("ok"):
        return "# tidy_gain: no word\n\n" + "\n".join(f"- {p}" for p in o.get("problems", [])) + "\n"
    lines = [f"# tidy_gain {o['verdict']} ({o['suite']}; informational until e12 is live)", "",
             f"tidy_gain: {o['verdict']} - {o['rule']}", "", f"Bar runs: {', '.join(o['bar'])}",
             f"Candidate runs: {', '.join(o['cand'])}", "",
             "| band | number | floor | boards | median change (+ closer) | closer | worse | state |",
             "|---|---|---|---|---|---|---|---|"]
    for bd, b in o["bands"].items():
        for k, v in b["numbers"].items():
            lines.append(f"| {bd} | {k} | {v['floor']} | {v['n']} | {v['median_change']} | {v['boards_closer']} | "
                         f"{v['boards_worse']} | {v['state']} |")
    lines += ["", f"Lost: {o['lost'] or 'none'}. T0/T1 added: {o['T0_T1_added'] or 'none'}. "
                  f"Mean T2 change {o['mean_T2_change']:+.6f}."]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    cfg = json.loads(Path(argv[0]).read_text())
    o = run(cfg)
    out = _p(cfg["out"])
    out.with_suffix(".json").write_text(json.dumps(o, indent=1))
    out.with_suffix(".md").write_text(md(o))
    print(json.dumps({"ok": o["ok"], "problems": o.get("problems", [])[:3], "tidy_gain": o.get("tidy_gain"),
                      "closer_bands": o.get("closer_bands"), "worse_bands": o.get("worse_bands"),
                      "n_domain": o.get("n_domain")}))
    return 0 if o["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
