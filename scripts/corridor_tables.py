"""Corridor measure tables (pcb-0rb6). Reads runs/builder/corridor/*/rows.json, conn.tsv, boards.tsv. No KiCad.
Writes corridor.tsv, summary.json, README.md under runs/builder/corridor/. Informational."""
import collections
import json
import subprocess
from pathlib import Path

OUT = Path("runs/builder/corridor")
SRC = Path("runs/builder/open-conn-human")
ALEPH = "pcbench__Aleste-520EX_aleste"
NBOARDS = 56


def tsv(p):
    ls = Path(p).read_text().splitlines()
    h = ls[0].split("\t")
    return [dict(zip(h, ln.split("\t"))) for ln in ls[1:]]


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


main()
