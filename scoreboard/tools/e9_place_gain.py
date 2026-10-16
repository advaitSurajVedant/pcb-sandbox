"""pcb-2mk2: the line_gain verdict for a placement-line version's 3 place-v2 e9 runs against the line's best on e9.

RULES (written 2026-10-16 09:45, cycle 20261016-093253-c1, while CAND's run 2 was running (job
e9-js4-confirm-r2-20261016-094412; its folder held board folders and meta.json, no rows.jsonl) and before any row of
CAND's runs 2 or 3 existed; CAND's run 1 is the screened run, read by e9_screen.py. Rule source: program.md "Plateau and
pivot rules", the bead pcb-2mk2, the lead's ruling PLAN c20261015-221552 (a placement layout tie-break reads only
clean boards whose placed bytes differ), and scoreboard/tools/e9_screen.py / e9_dev_gain.py, whose definitions this
tool keeps where they apply. A change is a new tool, never an edit; a next verdict is a new CFG file):
  input      CFG (JSON): table (an e9_tables.py place JSON holding every CAND and BEST run), out (stem), cand (3 run
             ids, the screened run first, distinct), cand_name, best (1 or 3 run ids), best_name, best_mean_T2 (the
             published mean, checked), screen (the screen report JSON of cand[0]), records (gpu-run job ids, optional:
             start and end copied beside). Each run's rows.jsonl is read again: its sha256 must equal the table's, its
             clean total the table's, its board set the suite file's (one row a board); the screen report's cand must
             be cand[0] with the same rows sha256; BEST's mean of its run means rounded to 6 places must equal
             best_mean_T2. A censored row (router or placer status "timeout") that reads clean is a problem. Any
             problem = no verdict. "control": true (a test cfg only) allows repeated cand ids.
  clean      P0_ok and tiers.clean_pass (e9_tables.is_clean, kind place). A = boards clean in EVERY BEST run (one BEST
             run counts as every run: the bead); C = boards clean in EVERY CAND run. Bands from the suite file.
  gained     C - A; lost = A - C (clean in every BEST run and unclean in ANY CAND run); both per band.
  T0/T1      a board fails when tiers.T0_integrity_ok is not True or tiers.T1_shorts > 0 (e9_screen.fails_t0t1).
             Added = boards that fail in ANY CAND run and do not fail in every BEST run.
  mean T2    each run's mean by the evaluator's rule (e9_screen.mean_t2: T2 with None as 0, every row); change =
             CAND's mean of its run means minus BEST's mean of its run means.
  layout     the four numbers (tiers.detail.layout.version) over the boards in C and A whose placed bytes
             (row sha256.placed) differ from every BEST run's in EVERY CAND run (the lead's ruling; "every" so that a
             board counts only when each CAND run placed it differently). Per board each side's value = the mean of its
             runs; a None in any run drops the board from that number; each side's mean rounded to 6 places. Better =
             higher side_by_side, lower wasted_mm2, via_spots, area_per_join_mm2. Equal = no side. Beside: the same
             numbers over C and A whose placed bytes differ in ANY CAND run, and over all of C and A (not deciding).
  guards     G = no board lost, no T0/T1 failure added, mean T2 change >= -0.005.
  verdict    line_gain yes when G holds and either
             (a) |C| - |A| >= 2, or (large boards in C) - (large boards in A) >= 1; or
             (b) |C| == |A|, at least one board in the deciding layout set, and the layout better on at least 2
                 numbers and worse on none.
             Else no, each failed condition named.
  re-run     none: runs 2 and 3 are the confirmation; no board is run a 4th time.
  beside     CAND per-run clean counts per band; CAND flips (clean in some CAND runs, not all); the screen's gained
             boards in each CAND run; censored and P0 failures per run; placed-bytes-equal counts.
  scope      the verdict only. A yes makes CAND the line's best on this release and suite (the lead records it); it
             promotes nothing (promotion needs the hidden test's not-worse, run by the Referee for a promote decision).

Usage: e9_place_gain.py CFG    writes OUT.json and OUT.md; prints one JSON line.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e9_place_best as pb  # noqa: E402
import e9_screen as sc  # noqa: E402
import e9_tables as et  # noqa: E402

LAYOUT = pb.LAYOUT
BANDS = et.BANDS
T2_FLOOR = -0.005


def clean(r: dict) -> bool:
    return et.is_clean("place", r)


def censored(r: dict) -> bool:
    return any((r.get(k) or {}).get("status") == "timeout" for k in ("router", "placer"))


def placed(r: dict):
    return (r.get("sha256") or {}).get("placed")


def lay(r: dict, k: str):
    return (pb.layout_of(r).get("version") or {}).get(k)


def layout(cand: list[dict], best: list[dict], boards: list[str]) -> dict:
    out: dict = {"boards": boards}
    for k in LAYOUT:
        xs = []
        for b in boards:
            cs, bs = [lay(r[b], k) for r in cand], [lay(r[b], k) for r in best]
            if all(v is not None for v in cs + bs):
                xs.append((sum(cs) / len(cs), sum(bs) / len(bs)))
        out[k] = {"n": len(xs), "best": round(sum(v for _, v in xs) / len(xs), 6) if xs else None,
                  "cand": round(sum(c for c, _ in xs) / len(xs), 6) if xs else None}
    return out


def sides(L: dict) -> dict:
    better = {"best": [], "cand": []}
    for k in LAYOUT:
        u, v = L[k]["best"], L[k]["cand"]
        if u is None or v is None or u == v:
            continue
        better["cand" if ((v > u) if k in pb.HIGHER_BETTER else (v < u)) else "best"].append(k)
    return better


def read(cfg: dict):
    table = json.loads((ROOT / cfg["table"]).read_text())
    suite = table["suite"]
    band = {b["id"]: b["band"] for b in et.manifest(suite)["boards"]}
    tab = {t["run"]: t for t in table["runs"]}
    runs, problems = {}, []
    if len(cfg["cand"]) != 3 or (len(set(cfg["cand"])) != 3 and not cfg.get("control")):
        problems.append("cand must name 3 distinct runs")
    if len(cfg["best"]) not in (1, 3):
        problems.append("best must name 1 or 3 runs")
    for run in dict.fromkeys(cfg["cand"] + cfg["best"]):
        if run not in tab:
            problems.append(f"run {run} not in the table")
            continue
        rows, sha = pb.read_rows(ROOT / tab[run]["dir"])
        by = {r["board"]: r for r in rows}
        if sha != tab[run]["rows_sha256"]:
            problems.append(f"{run}: sha {sha[:12]} != table {tab[run]['rows_sha256'][:12]}")
        if len(by) != len(rows) or set(by) != set(band):
            problems.append(f"{run}: board set differs from the suite file (or a repeated row)")
        if sum(clean(r) for r in rows) != tab[run]["table"]["clean"]:
            problems.append(f"{run}: clean total differs from the table's")
        bad = sorted(b for b, r in by.items() if censored(r) and clean(r))
        if bad:
            problems.append(f"{run}: censored rows read clean: {bad[:3]}")
        runs[run] = {"rows": by, "sha": sha, "tree": tab[run].get("tree")}
    scr = json.loads((ROOT / cfg["screen"]).read_text())
    if scr.get("cand") != cfg["cand"][0]:
        problems.append(f"screen cand {scr.get('cand')} != cand[0] {cfg['cand'][0]}")
    elif not problems and ((scr.get("runs") or {}).get(cfg["cand"][0]) or {}).get("rows_sha256") \
            != runs[cfg["cand"][0]]["sha"]:
        problems.append("screened run's rows sha256 differs from the table's")
    if not problems:
        mb = [sc.mean_t2(list(runs[v]["rows"].values())) for v in cfg["best"]]
        if round(sum(mb) / len(mb), 6) != cfg["best_mean_T2"]:
            problems.append(f"best mean {sum(mb) / len(mb):.6f} != cfg {cfg['best_mean_T2']}")
    return runs, band, suite, scr, problems


def main(argv: list[str]) -> int:
    cfg = json.loads(Path(argv[0]).read_text())
    if (ROOT / cfg["out"]).with_suffix(".json").resolve() == Path(argv[0]).resolve():
        print(json.dumps({"ok": False, "problems": ["out stem would overwrite the cfg file"]}))
        return 1
    runs, band, suite, scr, problems = read(cfg)
    if problems:
        print(json.dumps({"ok": False, "problems": problems}))
        return 1
    cand = [runs[v]["rows"] for v in cfg["cand"]]
    best = [runs[v]["rows"] for v in cfg["best"]]
    A = {b for b in band if all(clean(r[b]) for r in best)}
    C = {b for b in band if all(clean(r[b]) for r in cand)}
    gained, lost = sorted(C - A), sorted(A - C)
    large = lambda s: sum(1 for b in s if band[b] == "large")  # noqa: E731
    added01 = sorted(b for b in band if any(sc.fails_t0t1(r[b]) for r in cand)
                     and not all(sc.fails_t0t1(r[b]) for r in best))
    mb = [sc.mean_t2(list(r.values())) for r in best]
    mc = [sc.mean_t2(list(r.values())) for r in cand]
    m_best, m_cand = sum(mb) / len(mb), sum(mc) / len(mc)
    dT2 = m_cand - m_best
    G = {"none_lost": not lost, "no_T0_T1_added": not added01, "mean_T2": dT2 >= T2_FLOOR}
    both = sorted(C & A)
    bset = lambda b: {placed(r[b]) for r in best}  # noqa: E731
    diff_every = [b for b in both if all(placed(r[b]) not in bset(b) for r in cand)]
    diff_any = [b for b in both if any(placed(r[b]) not in bset(b) for r in cand)]
    L = layout(cand, best, diff_every)
    better = sides(L)
    way_a = (len(C) - len(A) >= 2) or (large(C) - large(A) >= 1)
    way_b = len(C) == len(A) and bool(diff_every) and len(better["cand"]) >= 2 and not better["best"]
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
                   f" layout way not met over {len(diff_every)} boards with differing placed bytes: cand better on "
                   f"{better['cand']}, best better on {better['best']}")
    rule = ("program.md gain rule (Plateau and pivot rules), 3 runs against " + str(len(best)) + ": "
            + (("way (a) more clean boards" if way_a else "way (b) equal clean, layout better") + " with guards G"
               if ok else "; ".join(why))
            + f"; clean in every run {len(C)} vs {len(A)} ({len(C) - len(A):+d}), lost {len(lost)}, "
              f"T0/T1 added {len(added01)}, mean T2 {dT2:+.6f}")
    facts = lambda r: {"clean": clean(r), "P0_ok": r.get("P0_ok"), "censored": censored(r),  # noqa: E731
                       "T2": (r.get("tiers") or {}).get("T2_legal_completion"),
                       "placed_eq_best": placed(r) in bset(r["board"])}
    cflips = {b: {"band": band[b], "cand": [facts(r[b]) for r in cand]}
              for b in sorted({b for b in band if any(clean(r[b]) for r in cand)} - C)}
    sgain = {b: {"band": band[b], "cand": [facts(r[b]) for r in cand]} for b in scr["compare"].get("gained", [])}
    bands = {bd: {"best_clean_every_run": sum(1 for b in A if band[b] == bd),
                  "cand_clean_every_run": sum(1 for b in C if band[b] == bd),
                  "cand_clean_per_run": [sum(1 for b in band if band[b] == bd and clean(r[b])) for r in cand],
                  "gained": [b for b in gained if band[b] == bd], "lost": [b for b in lost if band[b] == bd]}
             for bd in BANDS}
    lg = {"verdict": "yes" if ok else "no", "rule": rule,
          "vs": f"{cfg['best_name']} (line's best; e9 {suite}, {len(best)} run{'s' if len(best) > 1 else ''})"}
    rec = {}
    for j in cfg.get("records", []):
        d = ROOT / "runs" / "jobs" / j
        rec[j] = {"exit_code": (d / "exit_code").read_text().strip() if (d / "exit_code").exists() else None,
                  "commit": (d / "commit").read_text().strip() if (d / "commit").exists() else None}
    rep = {"tool": "scoreboard/tools/e9_place_gain.py", "cfg": argv[0], "suite": suite, "release": "e9",
           "cand": cfg["cand"], "cand_name": cfg["cand_name"], "best": cfg["best"], "best_name": cfg["best_name"],
           "table": cfg["table"], "screen": cfg["screen"],
           "rows_sha256": {k: runs[k]["sha"] for k in dict.fromkeys(cfg["cand"] + cfg["best"])},
           "trees": {k: runs[k]["tree"] for k in dict.fromkeys(cfg["cand"] + cfg["best"])},
           "line_gain": lg, "guards": G, "way_a": way_a, "way_b": way_b, "clean_change": len(C) - len(A),
           "large_change": large(C) - large(A), "layout_better": better,
           "clean": {"best_every_run": len(A), "cand_every_run": len(C),
                     "best_per_run": [sum(clean(r[b]) for b in band) for r in best],
                     "cand_per_run": [sum(clean(r[b]) for b in band) for r in cand]},
           "gained": gained, "lost": lost, "added_T0_T1": added01, "bands": bands,
           "mean_T2": {"best_runs": mb, "best_mean": round(m_best, 6), "cand_runs": mc,
                       "cand_mean_of_3": round(m_cand, 6), "change": round(dT2, 6)},
           "layout": L, "layout_beside": {"placed_differs_any_run": layout(cand, best, diff_any),
                                          "all_clean_in_both": layout(cand, best, both)},
           "placed_bytes": {"clean_in_both": len(both), "differ_every_run": len(diff_every),
                            "differ_any_run": len(diff_any)},
           "cand_flips": cflips, "screen_gained": sgain,
           "censored": {v: sorted(b for b, r in runs[v]["rows"].items() if censored(r)) for v in runs},
           "P0_fails": {v: sorted(b for b, r in runs[v]["rows"].items() if r.get("P0_ok") is not True) for v in runs},
           "re_run": "none: runs 2 and 3 are the confirmation", "records": rec,
           "rules": __doc__.split("RULES", 1)[1].split("Usage:", 1)[0].strip()}
    out = ROOT / cfg["out"]
    out.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    out.with_suffix(".md").write_text(markdown(rep))
    print(json.dumps({"ok": True, "line_gain": lg["verdict"], "clean_best_every_run": len(A),
                      "clean_cand_every_run": len(C), "gained": len(gained), "lost": len(lost),
                      "added01": len(added01), "dT2": round(dT2, 6), "layout_boards": len(diff_every)}))
    return 0


def markdown(rep: dict) -> str:
    f = lambda x: "-" if x is None else f"{x:.4f}"  # noqa: E731
    b, lg = rep["bands"], rep["line_gain"]
    md = [f"# line_gain: {rep['cand_name']} (3 runs) vs {rep['best_name']} ({rep['suite']}, e9)", "",
          f"Verdict: **line_gain {lg['verdict']}** ({lg['rule']}).", "",
          "| | small | medium | large | clean in every run | per run | mean T2 |", "|---|---|---|---|---|---|---|",
          f"| {rep['best_name']} | {b['small']['best_clean_every_run']} | {b['medium']['best_clean_every_run']} | "
          f"{b['large']['best_clean_every_run']} | {rep['clean']['best_every_run']} | "
          f"{'/'.join(map(str, rep['clean']['best_per_run']))} | {f(rep['mean_T2']['best_mean'])} |",
          f"| {rep['cand_name']} | {b['small']['cand_clean_every_run']} | {b['medium']['cand_clean_every_run']} | "
          f"{b['large']['cand_clean_every_run']} | {rep['clean']['cand_every_run']} | "
          f"{'/'.join(map(str, rep['clean']['cand_per_run']))} | {f(rep['mean_T2']['cand_mean_of_3'])} |", "",
          f"Gained ({len(rep['gained'])}): {', '.join(rep['gained']) or 'none'}.",
          f"Lost ({len(rep['lost'])}): {', '.join(rep['lost']) or 'none'}.",
          f"T0/T1 failures added: {', '.join(rep['added_T0_T1']) or 'none'}. Mean T2 change "
          f"{rep['mean_T2']['change']:+.6f} (floor {T2_FLOOR}).",
          f"Flips (clean in some {rep['cand_name']} runs, not all): {', '.join(rep['cand_flips']) or 'none'}.", "",
          f"Layout (deciding only at equal clean) over the {rep['placed_bytes']['differ_every_run']} boards clean on "
          f"both sides whose placed bytes differ in every run ({rep['placed_bytes']['clean_in_both']} clean on both "
          f"sides, {rep['placed_bytes']['differ_any_run']} differ in some run):", "",
          "| number | n | best | cand | n (all clean in both) | best | cand |", "|---|---|---|---|---|---|---|"]
    al = rep["layout_beside"]["all_clean_in_both"]
    md += [f"| {k} | {rep['layout'][k]['n']} | {f(rep['layout'][k]['best'])} | {f(rep['layout'][k]['cand'])} | "
           f"{al[k]['n']} | {f(al[k]['best'])} | {f(al[k]['cand'])} |" for k in LAYOUT]
    md += ["", f"Censored: {json.dumps(rep['censored'])}. P0 failures: {json.dumps(rep['P0_fails'])}.", "",
           "Rules: scoreboard/tools/e9_place_gain.py docstring (frozen before runs 2 and 3 existed); rows re-hashed "
           "against the table (sha256 in the .json). Promotes nothing."]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
