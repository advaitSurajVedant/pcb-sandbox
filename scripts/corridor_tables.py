"""Corridor measure tables (pcb-0rb6). Reads runs/builder/corridor/*/rows.json, conn.tsv, boards.tsv. No KiCad.
Writes corridor.tsv, summary.json, README.md under runs/builder/corridor/. Informational."""
import collections
import json
import subprocess
import sys
from pathlib import Path

OUT = Path("runs/builder/corridor")
SRC = Path("runs/builder/open-conn-human")
ALEPH = "pcbench__Aleste-520EX_aleste"
NBOARDS = 56


def tsv(p):
    ls = Path(p).read_text().splitlines()
    h = ls[0].split("\t")
    return [dict(zip(h, ln.split("\t"))) for ln in ls[1:]]


def build_b(conn, totals, rowsj, ids, big="pcbench__kitspace_120-channel-test-board".replace("pcbench__", "")):
    """Part B tables from made-up or real inputs. conn: part-B conn.tsv rows (dicts); totals: {board: connections};
    rowsj: {board: rows.json dict}; ids: the 35 place-v2 ids. Returns the summary dict (no file I/O)."""
    allrows = collections.defaultdict(list)
    for r in conn:
        allrows[r["board"]].append(r)
    cls_rows = []  # (board, class) per SAME-RULES row
    other = collections.defaultdict(collections.Counter)  # conn.tsv-only classes per board
    for b, rs in allrows.items():
        for k, r in enumerate(rs):
            if r["class"] != "SAME-RULES":
                other[b][r["class"]] += 1
    for b, d in rowsj.items():
        for r in d["rows"]:
            cls_rows.append((b, r["class"], allrows[b][r["i"]]))

    def tally(skip):
        rows = [x for x in cls_rows if x[0] != skip]
        cnt = collections.Counter(x[1] for x in rows)
        reach = collections.defaultdict(float)
        per = collections.defaultdict(collections.Counter)
        for b, c, _ in rows:
            per[b][c] += 1
        for b, cc in per.items():
            if b in ids:
                for c, k in cc.items():
                    reach[c] += k / totals[b] / len(ids)
        return {"rows": len(rows), "class_rows": dict(cnt), "reach": {c: round(v, 5) for c, v in reach.items()}}

    full, noal = tally(None), tally(big)

    def largest(t, c):
        cr = t["class_rows"]
        return bool(cr) and cr.get(c, 0) > max([v for k, v in cr.items() if k != c] or [0])

    word = "NO CLUSTER"
    for c in ("FREE", "TAKEN"):
        if largest(full, c) and largest(noal, c):
            word = c
            break
    o_reach = collections.defaultdict(float)
    for b, cc in other.items():
        if b in ids:
            for c, k in cc.items():
                o_reach[c] += k / totals[b] / len(ids)
    other_tbl = {b: dict(cc) for b, cc in sorted(other.items())}
    near = {}
    for b, rs in allrows.items():
        if 1 <= len(rs) <= 6:
            ov = {r["i"]: r["class"] for r in rowsj.get(b, {"rows": []})["rows"]}
            near[b] = [ov.get(k, r["class"]) for k, r in enumerate(rs)]
    return {"word": word, "all": full, "without_big": noal, "other_classes_per_board": other_tbl,
            "other_reach": {c: round(v, 5) for c, v in o_reach.items()}, "one_from_complete": near,
            "in_place_v2": sorted(b for b in allrows if b in ids)}


def main_b():
    conn = [r for r in tsv(SRC / "conn.tsv") if r["part"] == "B"]
    totals = {r["board"]: int(r["connections"]) for r in tsv(SRC / "boards.tsv") if r["part"] == "B"}
    ids = set(json.loads(Path("eval/suites/place-v2.json").read_text())["ids"])
    rowsj = {}
    for b in sorted({r["board"] for r in conn if r["class"] == "SAME-RULES"}):
        f = OUT / b / "rows.json"
        if f.exists():
            rowsj[b] = json.loads(f.read_text())
    s = build_b(conn, totals, rowsj, ids)
    line = (f"{s['word']}; reach FREE {s['all']['reach'].get('FREE', 0)} / TAKEN {s['all']['reach'].get('TAKEN', 0)} "
            f"against .01 on place-v2 (human placement, run r1, informational)")
    s["word_line"] = line
    s["boards_read"] = {b: d.get("item0_c") for b, d in rowsj.items()}
    s["script_hashes"] = {p: subprocess.run(["git", "hash-object", p], capture_output=True, text=True).stdout.strip()
                          for p in ("scripts/corridor_overlay.py", "scripts/corridor_pcbnew.py")}
    (OUT / "summary_b.json").write_text(json.dumps(s, indent=1))
    hdr = ["part", "board", "run", "net", "pad_a", "pad_b", "class", "blocker_nets", "blocker_items", "path_len_mm", "path_vias"]
    allrows = collections.defaultdict(list)
    for r in conn:
        allrows[r["board"]].append(r)
    out = [hdr]
    for b, d in rowsj.items():
        for r in d["rows"]:
            c = allrows[b][r["i"]]
            out.append(["B", b, d["run"], c["net"], c["pad_a"], c["pad_b"], r["class"], ";".join(r.get("blocker_nets") or []),
                        str(len(r.get("blocker_items") or [])), str(r.get("path_len", "")), str(r.get("path_vias", ""))])
    (OUT / "corridor_b.tsv").write_text("\n".join("\t".join(r) for r in out) + "\n")
    near = "; ".join(f"{b.split('_')[0]}: {','.join(v)}" for b, v in s["one_from_complete"].items())
    md = [line, "", "Informational; nothing routed; part B = the 12 place-v2 pool boards' human placement on the pin's final board (r1).",
          f"all: {s['all']['rows']} SAME-RULES rows {s['all']['class_rows']}; reach {s['all']['reach']}",
          f"without kitspace_120-channel-test-board: {s['without_big']['rows']} rows {s['without_big']['class_rows']}; "
          f"reach {s['without_big']['reach']}",
          f"not SAME-RULES (conn.tsv only), reach {s['other_reach']}: {s['other_classes_per_board']}",
          f"one connection from complete (1 to 6 open rows, class per row): {near}",
          "Reach = sum over place-v2 boards of rows / board's connections (boards.tsv, part B) / 35; bikedar has rows, no reach.",
          "Word rule fixed before data: class is the strictly largest SAME-RULES class in both counts.",
          "LIMITS: one route (r1) of the human placement, not placement-v4's or the search's.",
          "The human placement fails P0 under the scorer on 9 of 16 router-bound boards (void rows there).",
          "A FREE row says the human's path fits on the pin's final board, not that a router finds it.",
          "Pool tables' connections differ from boards.tsv on some boards (LED_port-status 136 vs 40): boards.tsv used."]
    (OUT / "README_b.md").write_text("\n".join(md) + "\n")
    print(line)
    print(json.dumps({"all": s["all"], "wo": s["without_big"], "other": s["other_reach"]})[:700])


def main():
    conn = [r for r in tsv(SRC / "conn.tsv") if r["part"] == "A"]
    allrows = collections.defaultdict(list)
    for r in conn:
        allrows[r["board"]].append(r)
    totals = {r["board"]: int(r["connections"]) for r in tsv(SRC / "boards.tsv") if r["part"] == "A"}
    same = {b: sum(1 for r in rs if r["class"] == "SAME-RULES") for b, rs in allrows.items()}
    same = {b: n for b, n in same.items() if n}
    out_rows = []
    per_board = {}
    for b in sorted(same):
        f = OUT / b / "rows.json"
        if not f.exists():
            per_board[b] = {"done": False, "why": "no rows.json", "same_rules": same[b]}
            continue
        d = json.loads(f.read_text())
        rows = d["rows"]
        done = bool(d.get("item0_c")) and len(rows) == same[b] and not any(r["class"] == "NO-OVERLAY" for r in rows)
        cnt = collections.Counter(r["class"] for r in rows)
        per_board[b] = {"done": done, "same_rules": same[b], "rows": len(rows), "item0_c": d.get("item0_c"),
                        "seconds": d.get("seconds"), "classes": dict(cnt), "connections": totals.get(b)}
        if not done:
            continue
        for r in rows:
            c = allrows[b][r["i"]]
            out_rows.append([d["part"], b, d["run"], c["net"], c["pad_a"], c["pad_b"], r["class"],
                             ";".join(r.get("blocker_nets") or []), str(len(r.get("blocker_items") or [])),
                             str(r.get("path_len", "")), str(r.get("path_vias", ""))])
    hdr = ["part", "board", "run", "net", "pad_a", "pad_b", "class", "blocker_nets", "blocker_items", "path_len_mm", "path_vias"]
    (OUT / "corridor.tsv").write_text("\n".join("\t".join(r) for r in [hdr] + out_rows) + "\n")

    def tally(skip):
        rows = [r for r in out_rows if r[1] != skip]
        n = len(rows)
        cls = collections.Counter(r[6] for r in rows)
        boards = sorted({r[1] for r in rows})
        bcls = {c: sum(1 for b in boards if any(r[1] == b and r[6] == c for r in rows)) for c in cls}
        reach = {}
        for c in ("FREE", "TAKEN"):
            s = 0.0
            for b in boards:
                k = sum(1 for r in rows if r[1] == b and r[6] == c)
                s += k / totals[b]
            reach[c] = round(s / NBOARDS, 5)
        return {"rows": n, "boards": len(boards), "class_rows": dict(cls), "class_boards": bcls, "reach": reach}

    full, noal = tally(None), tally(ALEPH)

    def holds(t, c):
        return t["class_rows"].get(c, 0) * 2 >= t["rows"] and t["class_boards"].get(c, 0) * 2 >= t["boards"]

    ndone = sum(1 for v in per_board.values() if v["done"])
    named = ["pcbench__kitspace_120-channel-test-board", ALEPH, "pcbench__kitspace_PSLab",
             "pcbench__kitspace_dropbot-front-panel", "pcbench__mearm-base-pcb_ServoPCB"]
    named_ok = all(per_board.get(b, {}).get("done") for b in named)
    failing = sum(1 for v in per_board.values() if v.get("item0_c") is False)
    word = "NO CLUSTER"
    for c in ("FREE", "TAKEN"):
        if holds(full, c) and holds(noal, c):
            word = c
            break
    if failing > 4:
        word = "NOT MEASURED"
    elif ndone < 12 or not named_ok:
        word = "PARTIAL"
    hist = collections.Counter()
    for r in out_rows:
        if r[6] == "TAKEN":
            n = len([x for x in r[7].split(";") if x])
            hist["1" if n <= 1 else "2-3" if n <= 3 else "4+"] += 1
    line = f"{word}; reach FREE {full['reach']['FREE']} / TAKEN {full['reach']['TAKEN']} against .01; boards done {ndone} of {len(same)}"
    hashes = {p: subprocess.run(["git", "hash-object", p], capture_output=True, text=True).stdout.strip()
              for p in ("scripts/corridor_overlay.py", "scripts/corridor_pcbnew.py")}
    summ = {"word_line": line, "with_aleste": full, "without_aleste": noal, "taken_blocker_nets_hist": dict(hist),
            "boards": per_board, "script_hashes": hashes}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    md = [line, "", "Informational; nothing routed; part A of dev-v2 (part B void in this bead).",
          f"with Aleste: {full['rows']} rows on {full['boards']} boards: {full['class_rows']}; boards per class {full['class_boards']}",
          f"without Aleste: {noal['rows']} rows on {noal['boards']} boards: {noal['class_rows']}; boards per class {noal['class_boards']}",
          f"reach (with / without Aleste): FREE {full['reach']['FREE']} / {noal['reach']['FREE']}, "
          f"TAKEN {full['reach']['TAKEN']} / {noal['reach']['TAKEN']}; gain rule 1 is +.01",
          f"TAKEN rows by number of blocker nets: {dict(hist)}",
          "Boards not done: " + (", ".join(b for b, v in per_board.items() if not v["done"]) or "none"),
          "Class rule fixed before data: word holds if class >= half of rows AND on >= half of boards, with and without Aleste."]
    (OUT / "README.md").write_text("\n".join(md) + "\n")
    print(line)
    print(json.dumps({"with": full, "without": noal, "hist": dict(hist)})[:900])


if __name__ == "__main__":
    if "--part" in sys.argv and sys.argv[sys.argv.index("--part") + 1] == "B":
        main_b()
    else:
        main()
