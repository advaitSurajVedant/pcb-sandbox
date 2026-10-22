"""pcb-932l: the tidy_gain word for a router-line version's runs of dev-v2-rs2 against the line's best's runs, by the
owner's answer (A) of 2026-10-22 06:34 (comms/rfc/2026-10-21-small-board-tidiness.md): "a version that loses no clean
board and is closer to the designers on at least 2 of the chosen tidiness numbers and worse on none is kept as the new
router". Informational until the scorer release that carries it (staged e12) is live; a clean-board gain stays a gain
by the existing line_gain rule, which this tool does not replace. Inputs come from a cfg file; a next word is a new
cfg, never a copy of this tool.

RULES (written 2026-10-22 ~08:50 PDT, cycle 20261022-082316-c1, from the bead pcb-932l and the lead's notes of REVIEW
c20261022-075719-c1 and PLAN c20261022-082316-c1; CHOSEN and FLOOR come from runs/referee/pcb-932l/analyze.py on
v37's 3 e10 runs, whose rule was written before any number was read. A change is a new tool or a new CHOSEN by the
lead's ruling before e12 is staged, never a quiet edit):
  numbers    scoreboard/tools/tidy_numbers.numbers(board, c) on each row's routed board (<run>/<board>/s0/
             routed.kicad_pcb, sha256 = the row's routed_sha256) and on the designer's board (the KiCad 9.0.8 resave,
             sha256 = the e11 structure record's designer_source_sha256); c = the record's c_mm.
  clean      e9_tables.is_clean AND not e9_tables.censored. A = boards clean in EVERY bar run, C = clean in EVERY
             candidate run. lost = A - C.
  new T0/T1  a board where some candidate run has T0_integrity_ok not True while it is True in ANY bar run, or
             T1_shorts > 0 or None while it is 0 in ANY bar run (screen_e11's rule).
  mean T2    e9_tables.tally mean_T2 per run (None as 0, all boards); change = mean of the candidate run means - mean
             of the bar run means; must be >= -0.005 (+1e-9 for rounding).
  domain     D = A & C, boards clean in every run on both sides (any band).
  change     per board in D and chosen number: side value = the median of that side's run values; dist(x) = |x - des|
             (two-sided) or max(0, x - des) (one-sided: being below the designer is never worse); change = dist(bar)
             - dist(candidate), positive = closer to the designer. A board with a None value is left out of that
             number. M = the median change over D.
  closer     M > FLOOR[k] + 1e-9; worse: M < -FLOOR[k] - 1e-9; else even.
  word       tidy_gain yes iff no board lost AND no new T0/T1 board AND the mean T2 change >= -0.005 AND closer on >= 2
             chosen numbers AND worse on none. Else no, each failed condition named.
  sides      a screen = 1 candidate run, a confirm = 3; the bar = the line's best's stored runs (v37: 3 e10 runs).

Usage: tidy_gain.py CFG.json   (cfg: suite, bar [run dirs], cand [run dirs], out (path stem), optional
       bar_rows_sha256 / cand_rows_sha256 lists; writes out.json + out.md; prints one JSON line)
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import censored, is_clean, manifest, read_run, tally  # noqa: E402

TOOL = "scoreboard/tools/tidy_gain.py"
DESIGNERS = ROOT / "runs/referee/pcb-nc4l/designer_k9"
# The pick of pcb-932l step 1 (runs/referee/pcb-932l/step1.json): number -> (side, floor). Pick rule: >= 7 of the 25
# small boards clean in all 3 v37 runs >= 25% from the designer, median spread < median gap, at most 4 by count.
CHOSEN = {"m5_side_by_side": ("two", 0.001), "m3_bends_per_10mm": ("two", 0.029), "m6_bundles": ("two", 0.0),
          "m4_axis": ("two", 0.001)}
T2_FLOOR = -0.005
NEED_CLOSER = 2


def dist(x: float, des: float, side: str) -> float:
    return max(0.0, x - des) if side == "one" else abs(x - des)


def new01(bar: list[dict], cand: dict) -> bool:
    t0 = any(b.get("t0") is True for b in bar) and cand.get("t0") is not True
    t1 = any(b.get("t1") == 0 for b in bar) and (cand.get("t1") is None or cand["t1"] > 0)
    return t0 or t1


def decide(bar: list[dict], cand: list[dict], des: dict, mean_bar: list[float], mean_cand: list[float],
           chosen: dict | None = None) -> dict:
    """bar/cand: one dict per run, board -> {"clean": bool, "t0": .., "t1": .., "nums": {k: value}}; des: board ->
    {k: value}; mean_*: each run's mean T2. Returns the word and its parts (see RULES)."""
    chosen = CHOSEN if chosen is None else chosen
    boards = sorted(set.intersection(*(set(r) for r in bar + cand)))
    A = {b for b in boards if all(r[b]["clean"] for r in bar)}
    C = {b for b in boards if all(r[b]["clean"] for r in cand)}
    lost = sorted(A - C)
    added = sorted(b for b in boards if any(new01([r[b] for r in bar], c[b]) for c in cand))
    dT2 = sum(mean_cand) / len(mean_cand) - sum(mean_bar) / len(mean_bar)
    D = sorted(A & C)
    per: dict = {}
    for k, (side, floor) in chosen.items():
        ch = {}
        for b in D:
            bv = [r[b]["nums"].get(k) for r in bar]
            cv = [r[b]["nums"].get(k) for r in cand]
            d = des.get(b, {}).get(k)
            if d is None or any(v is None for v in bv + cv):
                continue
            ch[b] = dist(statistics.median(bv), d, side) - dist(statistics.median(cv), d, side)
        m = statistics.median(ch.values()) if ch else None
        state = ("closer" if m is not None and m > floor + 1e-9 else
                 "worse" if m is not None and m < -floor - 1e-9 else "even")
        per[k] = {"side": side, "floor": floor, "n": len(ch), "median_change": None if m is None else round(m, 6),
                  "state": state, "boards_closer": sum(v > floor + 1e-9 for v in ch.values()),
                  "boards_worse": sum(v < -floor - 1e-9 for v in ch.values()),
                  "per_board": {b: round(v, 6) for b, v in ch.items()}}
    closer = [k for k in per if per[k]["state"] == "closer"]
    worse = [k for k in per if per[k]["state"] == "worse"]
    conds = {"none_lost": not lost, "no_T0_T1_added": not added, "mean_T2": dT2 >= T2_FLOOR - 1e-9,
             "closer_on_2": len(closer) >= NEED_CLOSER, "worse_on_none": not worse}
    why = []
    if lost:
        why.append(f"lost {len(lost)} of the {len(A)} boards clean in every bar run")
    if added:
        why.append(f"T0/T1 failures added on {len(added)} boards")
    if not conds["mean_T2"]:
        why.append(f"mean T2 change {dT2:+.6f} below {T2_FLOOR}")
    if not conds["closer_on_2"]:
        why.append(f"closer on {len(closer)} chosen numbers (needs {NEED_CLOSER})")
    if worse:
        why.append(f"worse on {', '.join(worse)}")
    ok = all(conds.values())
    rule = ("tidy gain (owner's answer (A), 2026-10-22): " + ("closer to the designers on " + ", ".join(closer)
            + ", worse on none, no board lost, no T0/T1 added, mean T2 within 0.005" if ok else "; ".join(why))
            + f"; {len(D)} boards clean in every run on both sides; mean T2 {dT2:+.6f}")
    return {"verdict": "yes" if ok else "no", "rule": rule, "conditions": conds, "closer": closer, "worse": worse,
            "numbers": per, "lost": lost, "T0_T1_added": added, "mean_T2_change": round(dT2, 6), "n_domain": len(D),
            "n_bar_clean_every": len(A), "n_cand_clean_every": len(C)}


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def load_run(run_dir: Path, suite: str, recs: dict, problems: list) -> tuple[dict, float, str]:
    from tidy_numbers import numbers
    from eval import structure

    kind, rows, _meta, rsha = read_run(run_dir)
    if kind != "dev":
        problems.append(f"{run_dir}: not a dev run (rows.jsonl); this tool reads dev runs only")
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
        out[r["board"]] = {"clean": is_clean("dev", r) and not censored("dev", r), "t0": tr.get("T0_integrity_ok"),
                           "t1": tr.get("T1_shorts"),
                           "nums": numbers(structure.read_board(p), float(recs[r["board"]]["c_mm"]))}
    return out, t["mean_T2"], rsha


def run(cfg: dict) -> dict:
    from tidy_numbers import numbers
    from eval import structure

    suite = cfg["suite"]
    recs = {b: e["record"] for b, e in json.loads((ROOT / f"eval/structure_records/{suite}.json").read_text())["boards"].items()}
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
    des = {}
    for b in sorted(recs):
        p = DESIGNERS / f"{b}.kicad_pcb"
        if hashlib.sha256(p.read_bytes()).hexdigest() != recs[b].get("designer_source_sha256"):
            problems.append(f"designer {b}: sha256 differs from the structure record")
            continue
        des[b] = numbers(structure.read_board(p), float(recs[b]["c_mm"]))
    head = {"tool": TOOL, "suite": suite, "bar": cfg["bar"], "cand": cfg["cand"],
            "bar_rows_sha256": sides["bar"][2], "cand_rows_sha256": sides["cand"][2], "chosen": CHOSEN}
    if problems:
        return head | {"ok": False, "problems": problems[:20]}
    res = decide(sides["bar"][0], sides["cand"][0], des, sides["bar"][1], sides["cand"][1])
    return head | {"ok": True, "tidy_gain": {"verdict": res["verdict"], "rule": res["rule"]}} | res


def md(o: dict) -> str:
    if not o.get("ok"):
        return "# tidy_gain: no word\n\n" + "\n".join(f"- {p}" for p in o.get("problems", [])) + "\n"
    lines = [f"# tidy_gain {o['verdict']} ({o['suite']}; informational until the release that carries it is live)",
             "", f"tidy_gain: {o['verdict']} - {o['rule']}", "", f"Bar runs: {', '.join(o['bar'])}",
             f"Candidate runs: {', '.join(o['cand'])}", "",
             "| number | side | floor | boards | median change (+ closer) | closer | worse | state |", "|---|---|---|---|---|---|---|---|"]
    for k, v in o["numbers"].items():
        lines.append(f"| {k} | {v['side']} | {v['floor']} | {v['n']} | {v['median_change']} | {v['boards_closer']} | "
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
                      "closer": o.get("closer"), "worse": o.get("worse"), "n_domain": o.get("n_domain")}))
    return 0 if o["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
