"""pcb-w7nj: the line_gain verdict for a router-line version's 3 dev-suite e9 runs against the line's best's 3 e9 runs.

RULES (written 2026-10-16 00:30, cycle 20261016-000437-c1, before any run beyond CAND's screened r1 existed: the
confirm job for r2 and r3 was not launched. Rule source: program.md "Plateau and pivot rules" (lines 100-107), the
bead pcb-w7nj, and the screen tool scoreboard/tools/e9_dev_screen.py, whose definitions this tool keeps word for word
where they apply. A change is a new tool, never an edit; a next verdict is a new CFG file):
  input      CFG (JSON): table (an e9_tables.py JSON holding every CAND and BEST run), out (stem), cand (3 run ids, the
             screened run first), cand_name, best (3 run ids), best_name, best_mean_T2 (the published 3-run mean,
             checked), screen (the screen report JSON of CAND's first run), watch ({label: [board ids]}), records
             (job records, optional: wall and CPU copied beside). Each run's results.jsonl is read again; its sha256
             must equal the table's, the board set must equal the suite file's; BEST's mean of 3 run means rounded to
             6 places must equal best_mean_T2; the screen report's cand must be cand[0] with the same rows sha256.
             Any miss = a problem and no verdict. A row with status "timeout" that reads clean is a problem too.
  clean      tiers.clean_pass is True (e9_tables.is_clean, kind dev). A = boards clean in EVERY BEST run; C = boards
             clean in EVERY CAND run. Size band per board from the suite file (small <= 120 pads, medium 121-250,
             large > 250).
  gained     C - A; lost = A - C (a board clean in every BEST run and unclean in ANY CAND run is lost); both per band.
  T0/T1      a board fails when tiers.T0_integrity_ok is not True, or tiers.T1_shorts is None or > 0. Added = boards
             that fail in ANY CAND run and do not fail in all 3 BEST runs.
  mean T2    the evaluator's rule (eval/compare.aggregate: T2 with None as 0, over all rows); change = CAND's mean of 3
             run means minus BEST's mean of 3 run means.
  layout     the four layout numbers of the version (tiers.detail.layout.version) over the boards in C and A that have
             the number in all 6 runs; each side's value on a board = the mean of its 3 runs; each side's mean over
             those boards, rounded to 6 places. Better = higher side_by_side, lower wasted_mm2, via_spots,
             area_per_join_mm2 (e9_place_best.HIGHER_BETTER). Equal = no side.
  guards     G = no board lost, no T0/T1 failure added, mean T2 change >= -0.005 (both ways).
  verdict    line_gain yes when G holds and either
             (a) |C| - |A| >= 2, or (large boards in C) - (large boards in A) >= 1; or
             (b) |C| == |A| and the layout is better on at least 2 numbers and worse on none.
             Else no, each failed condition named. rule = "way (a)" / "way (b)" with guards, or the failures.
  re-run     none: r2 and r3 are the confirmation (program.md: 3 runs confirm a gain; the brief's "at most one
             confirmation re-run of the boards that changed" is spent by them). No board is run a 4th time.
  beside     CAND per-run clean counts; CAND flips (clean in some CAND runs, not all: each run's open = suite nets -
             made, shorts, counted errors, status) and BEST flips; the screen's gained boards and their state in each
             CAND run; watch boards; censored per run (status "timeout"; listed); cap-flagged boards per CAND run.
  scope      the verdict only. A yes makes CAND the line's best on this release and suite (the lead records it); it
             promotes nothing: promotion needs the hidden test's "not worse" (program.md), run by the Referee only
             for a promote decision.

Usage: e9_dev_gain.py CFG    writes OUT.json and OUT.md; prints one JSON line.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e9_dev_screen as sc  # noqa: E402
import e9_place_best as pb  # noqa: E402
import e9_tables as et  # noqa: E402

LAYOUT = pb.LAYOUT
BANDS = et.BANDS
T2_FLOOR = -0.005


def clean(r: dict) -> bool:
    return et.is_clean("dev", r)


def layout(cand: list[dict], best: list[dict], boards: list[str]) -> dict:
    out: dict = {"boards": boards}
    for k in LAYOUT:
        xs = []
        for b in boards:
            cs, bs = [sc.lay(r[b], k) for r in cand], [sc.lay(r[b], k) for r in best]
            if all(v is not None for v in cs + bs):
                xs.append((sum(cs) / len(cs), sum(bs) / len(bs)))
        out[k] = {"n": len(xs), "best": round(sum(v for _, v in xs) / len(xs), 6) if xs else None,
                  "cand": round(sum(c for c, _ in xs) / len(xs), 6) if xs else None}
    return out


def read(cfg: dict) -> tuple[dict, dict, dict, str, list[str]]:
    table = json.loads((ROOT / cfg["table"]).read_text())
    suite = table.get("suite", "dev-v2-rs")
    tsha = {x["run"]: x["rows_sha256"] for x in table["runs"]}
    band = {b["id"]: b["band"] for b in et.manifest(suite)["boards"]}
    runs, problems = {}, []
    if len(cfg["cand"]) != 3 or len(cfg["best"]) != 3:
        problems.append("cand and best must name 3 runs each")
    for run in cfg["cand"] + cfg["best"]:
        rows, sha = sc.load(run, suite)
        if tsha.get(run) != sha:
            problems.append(f"{run}: sha {sha[:12]} != table {str(tsha.get(run))[:12]}")
        if set(rows) != set(band):
            problems.append(f"{run}: board set differs from the suite file")
        bad = sorted(b for b, r in rows.items() if r.get("status") == "timeout" and clean(r))
        if bad:
            problems.append(f"{run}: timeout rows read clean: {bad[:3]}")
        runs[run] = rows
    scr = json.loads((ROOT / cfg["screen"]).read_text())
    if scr.get("cand") != cfg["cand"][0]:
        problems.append(f"screen cand {scr.get('cand')} != cand[0] {cfg['cand'][0]}")
    elif (scr.get("rows_sha256") or {}).get(cfg["cand"][0]) != tsha.get(cfg["cand"][0]):
        problems.append("screened run's rows sha256 differs from the table's")
    if not problems:
        mb = [sc.mean_t2(runs[v]) for v in cfg["best"]]
        if round(sum(mb) / 3, 6) != cfg["best_mean_T2"]:
            problems.append(f"best mean of 3 {sum(mb) / 3:.6f} != cfg {cfg['best_mean_T2']}")
    return runs, band, tsha, suite, problems


def main(argv: list[str]) -> int:
    cfg = json.loads(Path(argv[0]).read_text())
    runs, band, tsha, suite, problems = read(cfg)
    if problems:
        print(json.dumps({"ok": False, "problems": problems}))
        return 1
    scr = json.loads((ROOT / cfg["screen"]).read_text())
    cand, best = [runs[v] for v in cfg["cand"]], [runs[v] for v in cfg["best"]]
    A = {b for b in band if all(clean(r[b]) for r in best)}
    C = {b for b in band if all(clean(r[b]) for r in cand)}
    gained, lost = sorted(C - A), sorted(A - C)
    large = lambda s: sum(1 for b in s if band[b] == "large")  # noqa: E731
    added01 = sorted(b for b in band if any(sc.fails01(r[b]) for r in cand)
                     and not all(sc.fails01(r[b]) for r in best))
    mb, mc = [sc.mean_t2(r) for r in best], [sc.mean_t2(r) for r in cand]
    m_best, m_cand = sum(mb) / 3, sum(mc) / 3
    dT2 = m_cand - m_best
    G = {"none_lost": not lost, "no_T0_T1_added": not added01, "mean_T2": dT2 >= T2_FLOOR}
    way_a = (len(C) - len(A) >= 2) or (large(C) - large(A) >= 1)
    L = layout(cand, best, sorted(C & A))
    better = {"best": [], "cand": []}
    for k in LAYOUT:
        u, v = L[k]["best"], L[k]["cand"]
        if u is None or v is None or u == v:
            continue
        better["cand" if ((v > u) if k in pb.HIGHER_BETTER else (v < u)) else "best"].append(k)
    way_b = len(C) == len(A) and bool(L["boards"]) and len(better["cand"]) >= 2 and not better["best"]
    ok = all(G.values()) and (way_a or way_b)
    why = []
    if not G["none_lost"]:
        why.append(f"lost {len(lost)} of the {len(A)} boards clean in every {cfg['best_name']} run")
    if not G["no_T0_T1_added"]:
        why.append(f"T0/T1 failures added on {len(added01)} boards")
    if not G["mean_T2"]:
        why.append(f"mean T2 change {dT2:+.6f} below {T2_FLOOR}")
    if not (way_a or way_b):
        why.append(f"clean change {len(C) - len(A):+d} (needs +2) and large change {large(C) - large(A):+d} (needs +1);"
                   f" layout way not met: cand better on {better['cand']}, best better on {better['best']}")
    rule = ("program.md gain rule (Plateau and pivot rules), 3 runs against 3: "
            + (("way (a) more clean boards" if way_a else "way (b) equal clean, layout better") + " with guards G"
               if ok else "; ".join(why))
            + f"; clean in every run {len(C)} vs {len(A)} ({len(C) - len(A):+d}), lost {len(lost)}, "
              f"T0/T1 added {len(added01)}, mean T2 {dT2:+.6f}")
    sf = lambda r: sc.facts(r)  # noqa: E731
    cflips = {b: {"band": band[b], "cand": [sf(r[b]) for r in cand], "best_clean": [clean(r[b]) for r in best]}
              for b in sorted({b for b in band if any(clean(r[b]) for r in cand)} - C)}
    bflips = {b: {"band": band[b], "best_clean": [clean(r[b]) for r in best], "cand_clean": [clean(r[b]) for r in cand]}
              for b in sorted({b for b in band if any(clean(r[b]) for r in best)} - A)}
    sgain = {b: {"band": band[b], "cand": [sf(r[b]) for r in cand]} for b in scr.get("gained", [])}
    watch = {lab: {b: {"cand": [sf(r[b]) for r in cand], "best_clean": [clean(r[b]) for r in best]} for b in bs}
             for lab, bs in cfg.get("watch", {}).items()}
    rec = {}
    for p in cfg.get("records", []):
        rr = json.loads((ROOT / p).read_text())
        rec |= {x["id"]: {k: x.get(k) for k in ("wall_s", "cpu_s", "load_start", "load_end", "censored", "rc")}
                for x in rr.get("runs", [])}
        rec[p] = {"pinned": rr.get("pinned"), "affinity": rr.get("affinity")}
    bands = {bd: {"best_clean_every_run": sum(1 for b in A if band[b] == bd),
                  "cand_clean_every_run": sum(1 for b in C if band[b] == bd),
                  "gained": [b for b in gained if band[b] == bd], "lost": [b for b in lost if band[b] == bd]}
             for bd in BANDS}
    lg = {"verdict": "yes" if ok else "no", "rule": rule,
          "vs": f"{cfg['best_name']} (line's best; e9 {suite}, 3 runs)"}
    rep = {"tool": "scoreboard/tools/e9_dev_gain.py", "cfg": argv[0], "suite": suite, "release": "e9",
           "cand": cfg["cand"], "cand_name": cfg["cand_name"], "best": cfg["best"], "best_name": cfg["best_name"],
           "table": cfg["table"], "screen": cfg["screen"],
           "rows_sha256": {k: tsha[k] for k in cfg["cand"] + cfg["best"]},
           "line_gain": lg, "guards": G, "way_a": way_a, "way_b": way_b, "clean_change": len(C) - len(A),
           "large_change": large(C) - large(A), "layout_better": better,
           "clean": {"best_every_run": len(A), "cand_every_run": len(C),
                     "best_per_run": [sum(clean(r[b]) for b in band) for r in best],
                     "cand_per_run": [sum(clean(r[b]) for b in band) for r in cand]},
           "gained": gained, "lost": lost, "added_T0_T1": added01, "bands": bands,
           "mean_T2": {"best_runs": [round(m, 6) for m in mb], "best_mean_of_3": round(m_best, 6),
                       "cand_runs": [round(m, 6) for m in mc], "cand_mean_of_3": round(m_cand, 6),
                       "change": round(dT2, 6)},
           "layout": L, "cand_flips": cflips, "best_flips": bflips, "screen_gained": sgain, "watch": watch,
           "censored": {v: sorted(b for b, r in runs[v].items() if r.get("status") == "timeout")
                        for v in cfg["cand"] + cfg["best"]},
           "cap_flagged": {v: sorted(b for b, r in runs[v].items()
                                     if "cap" in ((r.get("tiers") or {}).get("flags") or [])) for v in cfg["cand"]},
           "re_run": "none: r2 and r3 are the confirmation", "record": rec,
           "rules": __doc__.split("RULES", 1)[1].split("Usage:", 1)[0].strip()}
    out = ROOT / cfg["out"]
    out.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    out.with_suffix(".md").write_text(markdown(rep, band))
    print(json.dumps({"ok": True, "line_gain": lg["verdict"], "clean_best_every_run": len(A),
                      "clean_cand_every_run": len(C), "gained": len(gained), "lost": len(lost),
                      "added01": len(added01), "dT2": round(dT2, 6)}))
    return 0


def markdown(rep: dict, band: dict) -> str:
    f = et.fmt
    b, lg = rep["bands"], rep["line_gain"]
    lines = [f"# line_gain: {rep['cand_name']} vs the line's best {rep['best_name']} ({rep['suite']}, e9; "
             "3 runs against 3)", "",
             f"Verdict: **{lg['verdict']}** ({lg['rule']}).", "",
             "| | small | medium | large | clean | mean T2 (mean of 3) |", "|---|---|---|---|---|---|",
             f"| {rep['best_name']}, clean in every run of 3 | {b['small']['best_clean_every_run']} | "
             f"{b['medium']['best_clean_every_run']} | {b['large']['best_clean_every_run']} | "
             f"{rep['clean']['best_every_run']} of {len(band)} | {f(rep['mean_T2']['best_mean_of_3'])} |",
             f"| {rep['cand_name']}, clean in every run of 3 | {b['small']['cand_clean_every_run']} | "
             f"{b['medium']['cand_clean_every_run']} | {b['large']['cand_clean_every_run']} | "
             f"{rep['clean']['cand_every_run']} of {len(band)} | {f(rep['mean_T2']['cand_mean_of_3'])} |", "",
             f"Clean per run: {rep['best_name']} {rep['clean']['best_per_run']}, {rep['cand_name']} "
             f"{rep['clean']['cand_per_run']}.",
             f"Gained ({len(rep['gained'])}): " + (", ".join(f"{x} ({band[x]})" for x in rep["gained"]) or "none") + ".",
             f"Lost ({len(rep['lost'])}): " + (", ".join(f"{x} ({band[x]})" for x in rep["lost"]) or "none") + ".",
             f"T0/T1 failures added: {', '.join(rep['added_T0_T1']) or 'none'}. Mean T2 change: "
             f"{rep['mean_T2']['change']:+.6f} (floor -0.005).", "",
             f"Layout over the {len(rep['layout']['boards'])} boards clean in every run of both (each side = mean of "
             "its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):", "",
             "| number | n | best | cand |", "|---|---|---|---|"]
    for k in LAYOUT:
        x = rep["layout"][k]
        lines.append(f"| {k} | {x['n']} | {f(x['best'])} | {f(x['cand'])} |")
    lines += ["", f"Cand better on: {', '.join(rep['layout_better']['cand']) or 'none'}; best better on: "
              f"{', '.join(rep['layout_better']['best']) or 'none'}.", "",
              "Boards the candidate made clean in some runs, not all (per run: clean, open, shorts, errors):", ""]
    for x, v in rep["cand_flips"].items():
        lines.append(f"- {x} ({v['band']}): " + "; ".join(f"{c['clean']}, {c['open']}, {c['shorts']}, {c['errors']}"
                                                         for c in v["cand"]) + f"; best clean {v['best_clean']}")
    lines += ["", "The screen's gained boards, per candidate run (clean, open):", ""]
    for x, v in rep["screen_gained"].items():
        lines.append(f"- {x} ({v['band']}): " + "; ".join(f"{c['clean']}, {c['open']}" for c in v["cand"]))
    for lab, bs in rep["watch"].items():
        lines += ["", f"{lab}:", ""]
        for x, v in bs.items():
            lines.append(f"- {x} ({band[x]}): cand clean {[c['clean'] for c in v['cand']]}, open "
                         f"{[c['open'] for c in v['cand']]}; best clean {v['best_clean']}")
    lines += ["", f"line_gain: {lg['verdict']}, rule: {lg['rule']}, vs: {lg['vs']}", "",
              f"Rules: {rep['tool']} docstring. Rows sha256, layout per number, records: the .json beside this file.",
              ""]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
