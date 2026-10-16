"""pcb-3pzo: the SCREEN word for one dev-suite run of a router-line version against the line's best's 3 e9 runs.

RULES (written 2026-10-15 23:58, cycle 20261015-233055-c1, before this tool or the Referee read any row of the screened
run fr-keepout@v30-e9-r1; the job record's rows 56 and censored [] had been seen, no clean count. The bar is the
beads' (pcb-3pzo, pcb-gfqc) on program.md's Plateau and pivot rules. A change is a new tool, never an edit; a next
screen is a new CFG file):
  input      CFG (JSON): table (an e9_tables.py JSON holding CAND and every BEST run), out (stem), cand (run id),
             best (3 run ids), best_name, cand_name, best_mean_T2 (the published 3-run mean, checked), watch
             ({label: [board ids]}), record (the job record, optional: wall and CPU copied beside). Each run's
             results.jsonl is read again; its sha256 must equal the table's, the board set must equal the suite file's,
             and BEST's mean of 3 run means rounded to 6 places must equal best_mean_T2, else a problem and no word.
  clean      tiers.clean_pass is True (e9_tables.is_clean, kind dev). A = boards clean in EVERY BEST run; C = boards
             clean in CAND's one run. Size band per board from the suite file (small <= 120 pads, medium 121-250,
             large > 250).
  gained     C - A; lost = A - C; both per band.
  T0/T1      a board fails when tiers.T0_integrity_ok is not True, or tiers.T1_shorts is None or > 0. Added = boards
             that fail in CAND and do not fail in all 3 BEST runs.
  mean T2    the evaluator's rule (eval/compare.aggregate: T2 with None as 0, over all rows); change = CAND's run mean
             minus BEST's mean of 3 run means.
  layout     the four layout numbers of the version (tiers.detail.layout.version) over the boards in C and A (clean in
             CAND and in every BEST run) that have the number in CAND and in all 3 BEST runs; BEST's value on a board =
             the mean of its 3 runs. Each side's mean over those boards, rounded to 6 places. Better = higher
             side_by_side, lower wasted_mm2, via_spots, area_per_join_mm2 (e9_place_best.HIGHER_BETTER). Equal = no side.
  guards     G = no board lost, no T0/T1 failure added, mean T2 change >= -0.005. G applies to both ways (as
             e9_screen.py): the layout sentence replaces only the clean-count part of program.md's gain rule.
  word       SCREEN PASS when G holds and either
             (a) |C| - |A| >= 2, or (large boards in C) - (large boards in A) >= 1; or
             (b) |C| == |A| and the layout is better on at least 2 numbers and worse on none.
             Else SCREEN FAIL, each failed condition named.
  beside     flips (boards clean in some BEST runs, not all: CAND's state), watch boards (CAND's clean, open = suite
             nets - made, shorts, counted errors, status; each BEST run's clean), censored (status "timeout"; never
             clean, listed), cap-flagged boards in CAND.
  scope      one CAND run: a screen. PASS = 2 more CAND runs, then a line_gain verdict on 3 (a later tool). FAIL = no
             more runs; the line_gain field reads "no" with rule "screen" (one run, the bar not met). No promotion.

Usage: e9_dev_screen.py CFG    writes OUT.json and OUT.md; prints one JSON line.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e9_place_best as pb  # noqa: E402
import e9_tables as et  # noqa: E402

LAYOUT = pb.LAYOUT
BANDS = et.BANDS
T2_FLOOR = -0.005


def load(run: str, suite: str) -> tuple[dict, str]:
    raw = (ROOT / "runs/eval" / run / suite / "results.jsonl").read_bytes()
    rows = {}
    for ln in raw.decode().splitlines():
        if ln.strip():
            r = json.loads(ln)
            rows[r["board"]] = r
    return rows, hashlib.sha256(raw).hexdigest()


def fails01(r: dict) -> bool:
    t = r.get("tiers") or {}
    s = t.get("T1_shorts")
    return t.get("T0_integrity_ok") is not True or s is None or s > 0


def mean_t2(rows: dict) -> float:
    return sum((r.get("tiers") or {}).get("T2_legal_completion") or 0.0 for r in rows.values()) / len(rows)


def facts(r: dict) -> dict:
    t = r.get("tiers") or {}
    rj = (t.get("detail") or {}).get("required_joins") or {}
    op = (rj["suite_nets"] - rj["made"]) if "suite_nets" in rj and "made" in rj else None
    return {"clean": et.is_clean("dev", r), "open": op, "shorts": t.get("T1_shorts"),
            "errors": t.get("T3_drc_errors"), "status": r.get("status")}


def lay(r: dict, k: str):
    return ((((r.get("tiers") or {}).get("detail") or {}).get("layout") or {}).get("version") or {}).get(k)


def layout(cand: dict, best: list[dict], boards: list[str]) -> dict:
    out: dict = {"boards": boards}
    for k in LAYOUT:
        xs = []
        for b in boards:
            c, bs = lay(cand[b], k), [lay(run[b], k) for run in best]
            if c is not None and all(v is not None for v in bs):
                xs.append((c, sum(bs) / len(bs)))
        out[k] = {"n": len(xs), "best": round(sum(v for _, v in xs) / len(xs), 6) if xs else None,
                  "cand": round(sum(c for c, _ in xs) / len(xs), 6) if xs else None}
    return out


def main(argv: list[str]) -> int:
    cfg = json.loads(Path(argv[0]).read_text())
    table = json.loads((ROOT / cfg["table"]).read_text())
    suite = table.get("suite", "dev-v2-rs")
    tsha = {x["run"]: x["rows_sha256"] for x in table["runs"]}
    man = et.manifest(suite)
    band = {b["id"]: b["band"] for b in man["boards"]}
    runs, problems = {}, []
    for run in [cfg["cand"]] + cfg["best"]:
        rows, sha = load(run, suite)
        if tsha.get(run) != sha:
            problems.append(f"{run}: sha {sha[:12]} != table {str(tsha.get(run))[:12]}")
        if set(rows) != set(band):
            problems.append(f"{run}: board set differs from the suite file")
        runs[run] = rows
    if len(cfg["best"]) != 3:
        problems.append("best must name 3 runs")
    mb = [mean_t2(runs[v]) for v in cfg["best"]]
    if not problems and round(sum(mb) / len(mb), 6) != cfg["best_mean_T2"]:
        problems.append(f"best mean of 3 {sum(mb) / len(mb):.6f} != cfg {cfg['best_mean_T2']}")
    if problems:
        print(json.dumps({"ok": False, "problems": problems}))
        return 1
    cand, best = runs[cfg["cand"]], [runs[v] for v in cfg["best"]]
    A = {b for b in band if all(et.is_clean("dev", r[b]) for r in best)}
    C = {b for b in band if et.is_clean("dev", cand[b])}
    gained, lost = sorted(C - A), sorted(A - C)
    large = lambda s: sum(1 for b in s if band[b] == "large")  # noqa: E731
    added01 = sorted(b for b in band if fails01(cand[b]) and not all(fails01(r[b]) for r in best))
    m_best, m_cand = sum(mb) / 3, mean_t2(cand)
    dT2 = m_cand - m_best
    G = {"none_lost": not lost, "no_T0_T1_added": not added01, "mean_T2": dT2 >= T2_FLOOR}
    way_a = (len(C) - len(A) >= 2) or (large(C) - large(A) >= 1)
    L = layout(cand, best, sorted(C & A))
    better = {"best": [], "cand": []}
    for k in LAYOUT:
        u, v = L[k]["best"], L[k]["cand"]
        if u is None or v is None or u == v:
            continue
        cand_wins = (v > u) if k in pb.HIGHER_BETTER else (v < u)
        better["cand" if cand_wins else "best"].append(k)
    way_b = len(C) == len(A) and bool(L["boards"]) and len(better["cand"]) >= 2 and not better["best"]
    ok = all(G.values()) and (way_a or way_b)
    word = "SCREEN PASS" if ok else "SCREEN FAIL"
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
    rule = (("way (a)" if way_a else "way (b)") + " with guards G" if ok else "; ".join(why))
    anyb = {b for b in band if any(et.is_clean("dev", r[b]) for r in best)}
    flips = {b: {"band": band[b], "best_clean": [et.is_clean("dev", r[b]) for r in best], "cand": facts(cand[b])}
             for b in sorted(anyb - A)}
    watch = {lab: {b: {"cand": facts(cand[b]), "best_clean": [et.is_clean("dev", r[b]) for r in best]}
                   for b in bs} for lab, bs in cfg.get("watch", {}).items()}
    rec = {}
    if cfg.get("record"):
        rr = json.loads((ROOT / cfg["record"]).read_text())
        rec = {x["id"]: {k: x.get(k) for k in ("wall_s", "cpu_s", "load_start", "load_end", "censored", "rc")}
               for x in rr.get("runs", [])} | {"pinned": rr.get("pinned"), "affinity": rr.get("affinity")}
    bands = {bd: {"best_clean_every_run": sum(1 for b in A if band[b] == bd),
                  "cand_clean": sum(1 for b in C if band[b] == bd),
                  "gained": [b for b in gained if band[b] == bd], "lost": [b for b in lost if band[b] == bd]}
             for bd in BANDS}
    rep = {"tool": "scoreboard/tools/e9_dev_screen.py", "cfg": argv[0], "suite": suite, "release": "e9",
           "cand": cfg["cand"], "cand_name": cfg["cand_name"], "best": cfg["best"], "best_name": cfg["best_name"],
           "table": cfg["table"], "rows_sha256": {k: tsha[k] for k in [cfg["cand"]] + cfg["best"]},
           "word": {"word": word, "rule": rule, "guards": G, "way_a": way_a, "way_b": way_b,
                    "clean_change": len(C) - len(A), "large_change": large(C) - large(A),
                    "layout_better": better},
           "line_gain": {"verdict": "yes" if ok else "no",
                         "rule": ("screen pass, gain unconfirmed: 2 more runs decide" if ok else
                                  "screen (one run; program.md Plateau and pivot rules): " + rule),
                         "vs": f"{cfg['best_name']} (line's best; e9 {suite}, 3 runs)"} if not ok else
           {"verdict": "pending", "rule": "screen pass: line_gain after 3 runs", "vs": cfg["best_name"]},
           "clean": {"best_every_run": len(A), "cand": len(C),
                     "best_per_run": [sum(et.is_clean("dev", r[b]) for b in band) for r in best]},
           "gained": gained, "lost": lost, "added_T0_T1": added01, "bands": bands,
           "mean_T2": {"best_runs": [round(m, 6) for m in mb], "best_mean_of_3": round(m_best, 6),
                       "cand": round(m_cand, 6), "change": round(dT2, 6)},
           "layout": L, "flips": flips, "watch": watch,
           "censored": sorted(b for b, r in cand.items() if r.get("status") == "timeout"),
           "cap_flagged": sorted(b for b, r in cand.items() if "cap" in ((r.get("tiers") or {}).get("flags") or [])),
           "record": rec, "rules": __doc__.split("RULES", 1)[1].split("Usage:", 1)[0].strip()}
    out = ROOT / cfg["out"]
    out.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    out.with_suffix(".md").write_text(markdown(rep, band))
    print(json.dumps({"ok": True, "word": word, "clean_best_every_run": len(A), "clean_cand": len(C),
                      "gained": len(gained), "lost": len(lost), "added01": len(added01), "dT2": round(dT2, 6)}))
    return 0


def markdown(rep: dict, band: dict) -> str:
    f = et.fmt
    w, b = rep["word"], rep["bands"]
    lines = [f"# SCREEN: {rep['cand_name']} ({rep['cand']}) vs the line's best {rep['best_name']} "
             f"({rep['suite']}, e9; one run against 3)", "",
             f"Word: **{w['word']}** ({w['rule']}).", "",
             "| | small | medium | large | clean | mean T2 |", "|---|---|---|---|---|---|",
             f"| {rep['best_name']}, clean in every run of 3 | {b['small']['best_clean_every_run']} | "
             f"{b['medium']['best_clean_every_run']} | {b['large']['best_clean_every_run']} | "
             f"{rep['clean']['best_every_run']} of {len(band)} | {f(rep['mean_T2']['best_mean_of_3'])} (mean of 3) |",
             f"| {rep['cand_name']} r1 | {b['small']['cand_clean']} | {b['medium']['cand_clean']} | "
             f"{b['large']['cand_clean']} | {rep['clean']['cand']} of {len(band)} | {f(rep['mean_T2']['cand'])} |", "",
             f"Gained ({len(rep['gained'])}): " + (", ".join(f"{x} ({band[x]})" for x in rep["gained"]) or "none") + ".",
             f"Lost ({len(rep['lost'])}): " + (", ".join(f"{x} ({band[x]})" for x in rep["lost"]) or "none") + ".",
             f"T0/T1 failures added: {', '.join(rep['added_T0_T1']) or 'none'}. Mean T2 change: "
             f"{rep['mean_T2']['change']:+.6f} (floor -0.005). Censored: {', '.join(rep['censored']) or 'none'}.", "",
             f"Layout over the {len(rep['layout']['boards'])} boards clean in the candidate's run and in every run of "
             "the best (best's value = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, "
             "area per connection):", "", "| number | n | best | cand |", "|---|---|---|---|"]
    for k in LAYOUT:
        x = rep["layout"][k]
        lines.append(f"| {k} | {x['n']} | {f(x['best'])} | {f(x['cand'])} |")
    lines += ["", f"Cand better on: {', '.join(w['layout_better']['cand']) or 'none'}; best better on: "
              f"{', '.join(w['layout_better']['best']) or 'none'}.", "",
              "Boards clean in some runs of the best, not all (the candidate's state):", ""]
    for x, v in rep["flips"].items():
        c = v["cand"]
        lines.append(f"- {x} ({v['band']}): best clean {v['best_clean']}; cand clean {c['clean']}, open {c['open']}, "
                     f"shorts {c['shorts']}, errors {c['errors']}")
    for lab, bs in rep["watch"].items():
        lines += ["", f"{lab}:", ""]
        for x, v in bs.items():
            c = v["cand"]
            lines.append(f"- {x} ({band[x]}): cand clean {c['clean']}, open {c['open']}, shorts {c['shorts']}, "
                         f"errors {c['errors']}, status {c['status']}; best clean per run {v['best_clean']}")
    lines += ["", f"line_gain: {rep['line_gain']['verdict']}, rule: {rep['line_gain']['rule']}, "
              f"vs: {rep['line_gain']['vs']}", "",
              f"Rules: {rep['tool']} docstring. Rows sha256, layout per number, record: the .json beside this file.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
