"""Per-board compare of two candidate reports on one suite, plus a track-width scan of the new run (pcb-zwy).

Usage (main tree):
  python3 scoreboard/tools/compare_reports.py --new scoreboard/reports/<new>.json --old scoreboard/reports/<old>.json \
      [--width runs/eval/<id>/<suite>] [--inputs runs/suites/<suite>] [--out runs/referee/<name>.json]
Inputs: two scoreboard/reports/*.json (report_candidate.py output) for the same suite. Informational: the
report's own decision is the result; this explains it board by board.
Per board: T2 new/old/delta, tolerance (0.03 for kit-dev-coldfire* and video*, else 0.01; pcb-6sh) and a
regressed flag (delta < -tol), unconnected_legal, T1, T3 with error_types, deleted_copper, vias, runtime_s,
status, clean_pass, candidate_info.reroute, and the eval.compare result (win/loss/tie + deciding tier).
Suite: W/T/L per tier, rule A (ADR-0006: no T0-T3 loss and >= 1 T0-T3 win), aggregates of both reports.
--width: for every <board>/s<seed>/routed.kicad_pcb, track (segment, arc) widths: min, count < 0.1 mm, count
== 0, and the same for new copper (tracks not in the input board, matched on layer/start/end/width; input from
--inputs, default runs/suites/<report suite>). A board is flagged when new copper has a track < 0.1 mm.
Prints at most 20 lines (header, aggregates, W/T/L, regressions, width flags, changed boards); full JSON to --out
(default runs/referee/compare-<new stem>--<old stem>.json).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MAIN))
from eval import compare  # noqa: E402

WIDE = ("kit-dev-coldfire", "video")  # T2 tolerance 0.03 (pcb-6sh), else 0.01
TRIVIAL = ("test_pads_inside_pads", "ecc83-pp", "ecc83-pp_v2", "custom_pads_test")
NARROW_MM = 0.1
RR_KEYS = ("before", "after", "stopped", "skipped", "s", "accepted", "rounds")
TRACK = re.compile(r"\((segment|arc)\b(.*?)\n\s*\)", re.S)
FIELD = {k: re.compile(rf"\({k} ([^()]*)\)") for k in ("start", "mid", "end", "width", "layer")}
MAX_LINES = 20


def tol_for(board: str) -> float:
    return 0.03 if any(board.startswith(w) for w in WIDE) else 0.01


def tracks(path: Path) -> list[tuple]:
    """(kind, layer, start, mid, end, width) of every segment and arc of a .kicad_pcb (width float, rest text)."""
    out = []
    for m in TRACK.finditer(path.read_text(errors="replace")):
        f = {k: (r.search(m.group(2)) or [None, None])[1] for k, r in FIELD.items()}
        if f["width"] is None:
            continue
        out.append((m.group(1), (f["layer"] or "").strip('"'), f["start"], f["mid"], f["end"], float(f["width"])))
    return out


def width_stats(routed: Path, inp: Path | None) -> dict:
    rt = tracks(routed)
    ws = [t[-1] for t in rt]
    new = list((Counter(rt) - Counter(tracks(inp))).elements()) if inp and inp.exists() else None
    nw = [t[-1] for t in new] if new is not None else None
    return {"tracks": len(ws), "min": min(ws) if ws else None, "below_0.1": sum(w < NARROW_MM for w in ws),
            "zero": sum(w == 0 for w in ws), "input": str(inp) if inp and inp.exists() else None,
            "new_tracks": len(nw) if nw is not None else None, "new_min": min(nw) if nw else None,
            "new_below_0.1": sum(w < NARROW_MM for w in nw) if nw is not None else None,
            "new_zero": sum(w == 0 for w in nw) if nw is not None else None}


def width_scan(run_dir: Path, inputs: Path | None) -> dict:
    """Per board (seed): width_stats of <run_dir>/<board>/s<seed>/routed.kicad_pcb; flagged list."""
    boards = {}
    for p in sorted(run_dir.glob("*/s*/routed.kicad_pcb")):
        board, seed = p.parts[-3], p.parts[-2]
        inp = inputs / board / "input.kicad_pcb" if inputs else None
        boards[f"{board}/{seed}"] = width_stats(p, inp)
    flagged = sorted(k for k, v in boards.items()
                     if (v["new_below_0.1"] if v["new_below_0.1"] is not None else v["below_0.1"]) > 0)
    return {"run_dir": str(run_dir), "inputs": str(inputs) if inputs else None, "boards_scanned": len(boards),
            "threshold_mm": NARROW_MM, "flagged": flagged, "boards": boards}


def by_board(report: dict) -> dict[str, list[dict]]:
    g: dict[str, list[dict]] = {}
    for r in report["boards"]:
        g.setdefault(r["board"], []).append(r)
    return g


def board_row(board: str, rn: list[dict], ro: list[dict]) -> dict:
    vn, vo = compare.board_value([r["tiers"] for r in rn]), compare.board_value([r["tiers"] for r in ro])
    res, tier = compare.compare_board(vn, vo)
    n, o = rn[0], ro[0]  # detail and candidate_info from the first seed
    dn, do = n.get("detail") or {}, o.get("detail") or {}
    rr = [((r.get("candidate_info") or {}).get("reroute") or {}) for r in (n, o)]
    d = None if vn["T2"] is None or vo["T2"] is None else vn["T2"] - vo["T2"]
    tol = tol_for(board)
    return {
        "board": board, "seeds": [len(rn), len(ro)], "result": res, "tier": tier,
        "T2": [None if v is None else round(v, 4) for v in (vn["T2"], vo["T2"])],
        "d": None if d is None else round(d, 4), "tol": tol,
        "regressed": (vn["T2"] is None and vo["T2"] is not None) or (d is not None and d < -tol),
        "unconn": [dn.get("unconnected_legal"), do.get("unconnected_legal")], "required": dn.get("required"),
        "T0": [vn["T0"], vo["T0"]], "T1": [vn["T1"], vo["T1"]], "T3": [vn["T3"], vo["T3"]],
        "err": [sorted((dn.get("error_types") or {}).items()), sorted((do.get("error_types") or {}).items())],
        "deleted_copper": [dn.get("deleted_copper"), do.get("deleted_copper")],
        "vias": [vn["T5_vias"], vo["T5_vias"]], "runtime": [vn["T5_runtime_s"], vo["T5_runtime_s"]],
        "status": [n.get("status"), o.get("status")], "flags": vn["flags"], "clean": [vn["clean"], vo["clean"]],
        "reroute": [{k: x[k] for k in RR_KEYS if k in x} for x in rr], "trivial": board in TRIVIAL,
    }


def changed(r: dict) -> bool:
    return any(r[k][0] != r[k][1] for k in ("T0", "T1", "T2", "T3", "clean", "status"))


def compare_reports(new: dict, old: dict) -> dict:
    gn, go = by_board(new), by_board(old)
    common = sorted(set(gn) & set(go))
    rows = [board_row(b, gn[b], go[b]) for b in common]
    wlt, by_tier = {"win": 0, "tie": 0, "loss": 0}, {}
    for r in rows:
        wlt[r["result"]] += 1
        if r["tier"]:
            by_tier.setdefault(r["tier"], {"win": 0, "loss": 0})[r["result"]] += 1
    t03 = [by_tier.get(t, {"win": 0, "loss": 0}) for t in ("T0", "T1", "T2", "T3")]
    t03_w, t03_l = sum(t["win"] for t in t03), sum(t["loss"] for t in t03)
    same = {k: [new.get(k), old.get(k)] for k in ("evaluator", "suite_version", "suite_sha256", "budget",
                                                  "kicad_version")}
    return {
        "new": {k: new.get(k) for k in ("id", "evaluator", "status", "router_commit", "suite_version", "decision",
                                        "reason")} | {"champion": (new.get("champion") or {}).get("id")},
        "old": {k: old.get(k) for k in ("id", "evaluator", "status", "router_commit", "suite_version", "decision",
                                        "reason")} | {"champion": (old.get("champion") or {}).get("id")},
        "mismatch": sorted(k for k, v in same.items() if v[0] != v[1]),
        "only_new": sorted(set(gn) - set(go)), "only_old": sorted(set(go) - set(gn)), "n": len(rows),
        "wlt": [wlt["win"], wlt["tie"], wlt["loss"]], "per_tier": by_tier,
        "rule_a": {"t0_t3_wins": t03_w, "t0_t3_losses": t03_l, "holds": t03_l == 0 and t03_w >= 1},
        "regressed": [r["board"] for r in rows if r["regressed"]],
        "changed": [r["board"] for r in rows if changed(r)],
        "agg_new": new.get("aggregate"), "agg_old": old.get("aggregate"),
        "max_runtime": max(((r["runtime"][0] or 0, r["board"]) for r in rows), default=None),
        "clean_n": [sum(r["clean"][0] == 1.0 for r in rows), sum(r["clean"][1] == 1.0 for r in rows)],
        "rows": rows,
    }


def short(board: str, n: int = 28) -> str:
    return board.split("__")[-2] if "__" in board else board[:n]


def fmt_row(r: dict) -> str:
    rr = r["reroute"][0]
    rrs = f" rr {rr.get('before')}->{rr.get('after')}" if "before" in rr else ""
    return (f"{short(r['board'])}: {r['result']}/{r['tier']} T2 {r['T2'][0]}<-{r['T2'][1]} d {r['d']} tol {r['tol']}"
            f" unc {r['unconn']} T1 {r['T1']} T3 {r['T3']} clean {r['clean']} st {r['status']}{rrs}")


def summary_lines(res: dict, width: dict | None) -> list[str]:
    a, b = res["agg_new"] or {}, res["agg_old"] or {}
    nn, oo = res["new"], res["old"]
    r3 = lambda x: None if x is None else round(x, 4)  # noqa: E731
    head = [f"new {nn['id']} {nn['router_commit']} {nn['evaluator']} {nn['suite_version']} ({nn['decision']}) vs "
            f"old {oo['id']} {oo['router_commit']} {oo['evaluator']} {oo['suite_version']}; n {res['n']}"
            + (f"; MISMATCH {res['mismatch']}" if res["mismatch"] else "")
            + (f"; only_new {len(res['only_new'])} only_old {len(res['only_old'])}"
               if res["only_new"] or res["only_old"] else ""),
            f"agg new/old: mean_T2 {r3(a.get('mean_T2'))}/{r3(b.get('mean_T2'))} clean {res['clean_n']} "
            f"T1 {a.get('total_T1')}/{b.get('total_T1')} T0f {a.get('T0_failures')}/{b.get('T0_failures')} "
            f"mean_T3 {r3(a.get('mean_T3'))}/{r3(b.get('mean_T3'))} vias {a.get('total_vias')}/{b.get('total_vias')}"
            f" max_rt {res['max_runtime']}",
            f"W/T/L {res['wlt'][0]}/{res['wlt'][1]}/{res['wlt'][2]} per_tier {json.dumps(res['per_tier'])} "
            f"rule A {'holds' if res['rule_a']['holds'] else 'fails'} (T0-T3 wins {res['rule_a']['t0_t3_wins']}, "
            f"losses {res['rule_a']['t0_t3_losses']})"]
    rows = {r["board"]: r for r in res["rows"]}
    body = [f"REGRESSED {fmt_row(rows[k])}" for k in res["regressed"]]
    if width is not None:
        fl = width["flagged"]
        body.append(f"width < {NARROW_MM} mm on new copper: {len(fl)}/{width['boards_scanned']} boards")
        for k in fl:
            v = width["boards"][k]
            body.append(f"NARROW {short(k.split('/')[0])}: new {v['new_below_0.1']} < 0.1 mm, {v['new_zero']} zero, "
                        f"new_min {v['new_min']} (all tracks: {v['below_0.1']} < 0.1, min {v['min']})")
    body += [f"changed {fmt_row(rows[k])}" for k in res["changed"] if k not in res["regressed"]]
    room = MAX_LINES - 1 - len(head)  # the last line names the --out file
    if len(body) > room:
        body = body[:room - 1] + [f"... {len(body) - room + 1} more lines in the --out JSON"]
    return head + body


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--new", required=True, help="new report json (scoreboard/reports/...)")
    ap.add_argument("--old", required=True, help="old report json, same suite")
    ap.add_argument("--width", help="new run dir (runs/eval/<id>/<suite>) to scan for tracks < 0.1 mm")
    ap.add_argument("--inputs", help="suite input dir for --width (default runs/suites/<suite of --new>)")
    ap.add_argument("--out", help="full JSON (default runs/referee/compare-<new stem>--<old stem>.json)")
    a = ap.parse_args(argv)
    pn, po = Path(a.new), Path(a.old)
    new, old = json.loads(pn.read_text()), json.loads(po.read_text())
    res = compare_reports(new, old)
    res["files"] = {"new": str(pn), "old": str(po)}
    width = None
    if a.width:
        inputs = Path(a.inputs) if a.inputs else MAIN / "runs/suites" / (new.get("suite") or "")
        width = width_scan(Path(a.width), inputs if inputs.is_dir() else None)
        res["width"] = width
    out = Path(a.out) if a.out else MAIN / "runs/referee" / f"compare-{pn.stem}--{po.stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=str))
    lines = summary_lines(res, width)
    shown = out.relative_to(MAIN) if out.is_relative_to(MAIN) else out
    print("\n".join(lines[:MAX_LINES - 1] + [f"full JSON: {shown}"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
