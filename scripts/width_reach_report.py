"""pcb-7a12: table 1, controls, word and summary.json from the raw_L/raw_P files that
measure_escape_width.py wrote under runs/builder/width-reach. Informational."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure_escape_width import INPUTS, B_ROOT, ROOT, dsn_classes, pro_info, word_of  # noqa: E402

OUT = os.path.join(ROOT, "runs/builder/width-reach")
UNIT = {"um": 0.001, "mm": 1.0, "mil": 0.0254}


def rows_of(rel, name):
    out = {}
    for ln in open(os.path.join(ROOT, rel, name)):
        r = json.loads(ln)
        out[r["board"]] = r
    return out


def dsn_widths(path):
    txt = open(path, errors="replace").read()
    m = re.search(r"\(resolution (\w+)", txt)
    sc = UNIT.get(m.group(1), 0.001) if m else 0.001
    ws = [float(x) * sc for x in re.findall(r"\(width ([0-9.]+)\)", txt)]
    return (min(ws), max(ws)) if ws else (None, None)


def table1(suite, root, rows, files, tol):
    out, n_def, inc_def, ub_def, n_r, inc_r, ub_r = [], 0, 0, 0.0, 0, 0, 0.0
    for b in sorted(rows):
        dsn, pro = files(b)
        wmin, cls = pro_info(pro)
        t2 = rows[b]["tiers"]["T2_legal_completion"]
        t2 = 0.0 if t2 is None else t2
        dmin, dmax = dsn_widths(dsn)
        dw = cls.get("Default", (None, None))[0]
        ratio = dw / wmin if dw and wmin else None
        above = dw is not None and dw > wmin + tol
        if above:
            n_def += 1
            if t2 < 1:
                inc_def += 1
                ub_def += 1 - t2
        if above and ratio is not None and ratio >= 1.5:
            n_r += 1
            if t2 < 1:
                inc_r += 1
                ub_r += 1 - t2
        out.append("\t".join([suite, b, f"{wmin:.4f}",
                              ";".join(f"{k}:{v[0]}/{v[1]}" for k, v in sorted(cls.items())),
                              "" if dmin is None else f"{dmin:.4f}", "" if dmax is None else f"{dmax:.4f}",
                              f"{t2:.4f}", "" if ratio is None else f"{ratio:.3f}"]))
    n = len(rows)
    return out, {"boards": n, "default_above_min": n_def, "of_those_incomplete": inc_def,
                 "upper_bound": ub_def / n, "ratio_ge_1.5": n_r, "ratio_ge_1.5_incomplete": inc_r,
                 "ratio_ge_1.5_upper_bound": ub_r / n}


def escape_classes(table2_path, suite, roots):
    """ESCAPE rows: net class per net (Default vs own class) from the DSN."""
    res = {}
    for ln in open(table2_path).read().splitlines()[1:]:
        f = ln.split("\t")
        if f[0] != suite or f[-1] != "ESCAPE":
            continue
        b, net = f[1], f[2]
        nc, _ = dsn_classes(os.path.join(roots[suite], b, *roots["dsn_" + suite]))
        res.setdefault(b, []).append((net, nc.get(net, "kicad_default")))
    return {b: {"n": len(v), "non_default": sorted({c for _, c in v if c != "kicad_default"})}
            for b, v in res.items()}


def main():
    A_root = os.path.join(ROOT, INPUTS["A"])
    B_root = os.path.join(ROOT, B_ROOT)
    A_rows = rows_of(INPUTS["A"], "rows.jsonl")
    B_rows = rows_of(B_ROOT, "results.jsonl")
    fa = lambda b: (os.path.join(A_root, b, "fr-work", "board.dsn"), os.path.join(A_root, b, "placed.kicad_pro"))
    fb = lambda b: (os.path.join(B_root, b, "s0", "fr-work", "board.dsn"), os.path.join(B_root, b, "s0", "input.kicad_pro"))
    lines = ["suite\tboard\tW_min\tclasses(name:width/clearance)\tdsn_width_min\tdsn_width_max\tT2\tratio"]
    s1 = {}
    for tol in (1e-6, 0.01):
        la, sa = table1("A", A_root, A_rows, fa, tol)
        lb, sb = table1("B", B_root, B_rows, fb, tol)
        s1[f"tol_{tol}"] = {"A": sa, "B": sb}
        if tol == 0.01:
            lines += la + lb
    open(os.path.join(OUT, "table1.tsv"), "w").write("\n".join(lines) + "\n")
    L = json.load(open(os.path.join(OUT, "raw_L.json")))["inputs"]
    P = json.load(open(os.path.join(OUT, "raw_P.json")))["inputs"]
    # table2 = reading P rows (the reading of the word), both suites
    tp = open(os.path.join(OUT, "table2_P.tsv")).read()
    open(os.path.join(OUT, "table2.tsv"), "w").write(tp)
    ap, bp = P["A"], P["B"]
    ripe = ap["per_board"].get("newer-motor-controllers_stm32f407riser", {})
    kit = ap["per_board"].get("kitspace_120-channel-test-board", {})
    ctl = {
        "1_A_reading_P_40_escape_37_on_riser_R_.00788": ap["ESCAPE_total"] == 40 and ripe.get("ESCAPE") == 37
        and abs(ap["R"] - 0.00788) < 5e-6,
        "2_kitspace_0_escape": kit.get("ESCAPE") == 0,
        "3_A_reading_L_R_.00333": abs(L["A"]["R"] - 0.00333) < 5e-6,
    }
    mism = bp["drc_mismatch"]
    # a count at the report cap (499) is a cap effect, listed separately
    drc_ok = len(mism) <= 2
    roots = {"A": A_root, "B": B_root, "dsn_A": ("fr-work", "board.dsn"), "dsn_B": ("s0", "fr-work", "board.dsn")}
    esc = {"A": escape_classes(os.path.join(OUT, "table2_P.tsv"), "A", roots),
           "B": escape_classes(os.path.join(OUT, "table2_P.tsv"), "B", roots)}
    ge5 = {s: [b for b, v in P[s]["per_board"].items() if v.get("ESCAPE", 0) >= 5] for s in ("A", "B")}
    jobs = [d for d in os.listdir(os.path.join(ROOT, "runs/jobs"))
            if not os.path.exists(os.path.join(ROOT, "runs/jobs", d, "exit_code"))]
    measured = all(ctl.values()) and drc_ok and not jobs and bp["parsed"] >= 50
    word = word_of(bp["R"]) if measured else "NOT MEASURED"
    summ = {"label": "informational", "word": word, "word_from": "B (fr-keepout@v23-e7, dev-v2) under reading P",
            "table1": s1, "R": {"A_L": L["A"]["R"], "A_P": ap["R"], "B_L": L["B"]["R"], "B_P": bp["R"]},
            "escape_total": {"A_L": L["A"]["ESCAPE_total"], "A_P": ap["ESCAPE_total"],
                            "B_L": L["B"]["ESCAPE_total"], "B_P": bp["ESCAPE_total"]},
            "controls": ctl, "job_check": {"live_jobs": jobs},
            "drc_check": {"mismatch_boards": mism, "ok_leq_2": drc_ok, "field": "tiers.detail.unconnected_legal"},
            "drc_runs": bp["drc_stats"], "input_B_folder": B_ROOT,
            "w_rule_source": "stored board.dsn net classes (both suites), project file for W_min",
            "boards_ge5_escape": ge5, "escape_nets_by_board": esc,
            "boards_parsed": {"A": ap["parsed"], "B": bp["parsed"]}}
    json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    print(json.dumps({"word": word, "R": summ["R"], "controls": ctl, "drc_ok": drc_ok, "ge5": ge5,
                      "t1_A": s1["tol_1e-06"]["A"], "t1_B": s1["tol_1e-06"]["B"]}))


if __name__ == "__main__":
    main()
