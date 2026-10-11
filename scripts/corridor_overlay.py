"""pcb-0rb6: is the human's path of each SAME-RULES open connection FREE or TAKEN on the router's final board?

Routes nothing. Run: uv run python scripts/corridor_overlay.py --board <dev-v2 id|pool name> [--part A|B]
Output: runs/builder/corridor/<board>/{overlay.kicad_pcb,rows.json}; tables: scripts/corridor_tables.py.
Worker (pcbnew, system python): scripts/corridor_pcbnew.py.
"""
import collections
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")

OUT = Path("runs/builder/corridor")
SRC = Path("runs/builder/open-conn-human")
FIX = Path("runs/fixtures")
EVAL = Path("runs/eval")
POOL = Path("runs/builder/pool-ref-route")


def classify_rows(row_ids, added, violations, items):
    """Class per row. row_ids: list of row ids; added: {row id: set(uuid)}; violations: DRC violations
    (severity error only): [{"items": [uuid, ...]}]; items: {uuid: [kind, net, router_laid | 'ADDED']}.
    Returns {row id: (class or None, blocker_nets, blocker_items)}. None = no error names the row (FREE or STILL-OPEN).
    RULES first, then TAKEN, then CROSS (first match wins)."""
    owner = collections.defaultdict(set)
    for r, us in added.items():
        for u in us:
            owner[u].add(r)
    rules, taken, cross = set(), collections.defaultdict(set), set()
    rtypes = collections.defaultdict(set)
    for v in violations:
        us = v.get("items", [])
        mine = [u for u in us if u in owner]
        if not mine:
            continue
        rows = set().union(*(owner[u] for u in mine))
        others = [u for u in us if u not in owner]
        rcopper = [u for u in others if u in items and items[u][0] in ("seg", "arc", "via") and items[u][2] is True]
        if rcopper:
            for r in rows:
                taken[r].update(rcopper)
        elif others:
            rules.update(rows)
            for r in rows:
                rtypes[r].add(v.get("type", "?"))
        elif len(rows) > 1 or len(mine) > 1:
            cross.update(rows)
        else:
            rules.update(rows)  # one added item alone in an error: the rules' own
    res = {}
    for r in row_ids:
        if r in rules:
            res[r] = ("RULES", sorted(rtypes[r]), sorted(taken.get(r, ())))
        elif r in taken:
            nets = sorted({items[u][1] for u in taken[r]})
            res[r] = ("TAKEN", nets, sorted(taken[r]))
        elif r in cross:
            res[r] = ("CROSS", [], [])
        else:
            res[r] = (None, [], [])
    return res


def overlay_text(routed_text, adds):
    """The router's board text plus the added copper, as plain text (pcbnew's save rewrites nets of overlapping copper)."""
    import re

    codes = {}
    for m in re.finditer(r'\(net (\d+) "((?:[^"\\]|\\.)*)"\)', routed_text):
        codes[_norm(m.group(2).replace('\\"', '"').replace("\\\\", "\\")).strip()] = int(m.group(1))
    def f(v):
        return f"{v:.6f}".rstrip("0").rstrip(".")

    out = []
    for d in adds:
        code = codes.get(_norm(d["net"]).strip())
        if code is None:
            raise ValueError("net not in the router board: " + d["net"])
        if d["kind"] == "via":
            tok = {2: "blind ", 1: "micro "}.get(d["vtype"], "")
            drill = d["drill"] if d["drill"] > 0 else 0.3
            out.append(f'\t(via {tok}(at {f(d["at"][0])} {f(d["at"][1])}) (size {f(d["size"])}) (drill {f(drill)}) '
                       f'(layers "{d["layers"][0]}" "{d["layers"][1]}") (net {code}) (uuid "{d["uuid"]}"))\n')
        elif d["kind"] == "arc":
            out.append(f'\t(arc (start {f(d["start"][0])} {f(d["start"][1])}) (mid {f(d["mid"][0])} {f(d["mid"][1])}) '
                       f'(end {f(d["end"][0])} {f(d["end"][1])}) (width {f(d["width"])}) (layer "{d["layer"]}") '
                       f'(net {code}) (uuid "{d["uuid"]}"))\n')
        else:
            out.append(f'\t(segment (start {f(d["start"][0])} {f(d["start"][1])}) (end {f(d["end"][0])} {f(d["end"][1])}) '
                       f'(width {f(d["width"])}) (layer "{d["layer"]}") (net {code}) (uuid "{d["uuid"]}"))\n')
    i = routed_text.rstrip().rfind(")")
    return routed_text[:i] + "".join(out) + routed_text[i:]


def close_rows(job_path, plan_path, out_path):
    cp = subprocess.run(["/usr/bin/python3", "scripts/corridor_pcbnew.py", str(job_path), str(out_path), "close", str(plan_path)],
                        capture_output=True, text=True, timeout=1500)
    if cp.returncode != 0:
        raise RuntimeError("close phase failed: " + (cp.stdout + cp.stderr)[-300:])
    return {int(k): v for k, v in json.loads(Path(out_path).read_text()).items()}


def board_paths(part, board, run):
    if part == "A":
        base = EVAL / f"fr-keepout@v21-e7-{run}" / "dev-v2" / board / "s0"
        return base / "routed.kicad_pcb", base / "input.kicad_pcb", FIX / board.replace("pcbench__", "", 1) / "raw.kicad_pcb"
    base = POOL / board / run / "wd"
    return base / "routed.kicad_pcb", base / "placed.kicad_pcb", FIX / board / "raw.kicad_pcb"


def conn_rows(board):
    lines = (SRC / "conn.tsv").read_text().splitlines()[1:]
    return [ln.split("\t") for ln in lines if ln.split("\t")[1] == board]


def _norm(s):
    return s.replace("{", "").replace("}", "").replace("~", "")


def one_board(board, part="A"):
    from eval import drc, metrics

    t0 = time.time()
    allrows = conn_rows(board)
    run = allrows[0][2]
    routed, inp, human = board_paths(part, board, run)
    od = OUT / board
    od.mkdir(parents=True, exist_ok=True)
    res = {"board": board, "part": part, "run": run, "rows": []}
    rep = drc.run(routed, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]
    un = [u for u in rep.get("unconnected_items") or [] if len(u.get("items", [])) == 2]
    ok_c = len(un) == len(allrows)
    if ok_c:
        for u, r in zip(un, allrows):
            d = [x.get("description", "") for x in u["items"]]
            if not any(_norm(r[3]) in _norm(x) for x in d):
                ok_c = False
                break
    res["item0_c"] = ok_c
    jrows = []
    for k, (u, r) in enumerate(zip(un, allrows)):
        if r[6] != "SAME-RULES":
            continue
        jrows.append({"i": k, "net": _norm(r[3]).strip(), "ua": u["items"][0].get("uuid"), "ub": u["items"][1].get("uuid")})
    if not ok_c:
        res["note"] = f"item 0c: DRC lists {len(un)} open items, conn.tsv {len(allrows)} rows (or nets differ)"
    job = {"routed": str(routed.resolve()), "human": str(human.resolve()), "inp": str(inp.resolve()),
           "overlay": str((od / "overlay.kicad_pcb").resolve()), "rows": jrows}
    (od / "job.json").write_text(json.dumps(job))
    cp = subprocess.run(["/usr/bin/python3", "scripts/corridor_pcbnew.py", str(od / "job.json"), str(od / "worker.json")],
                        capture_output=True, text=True, timeout=1500)
    if cp.returncode != 0 or not ok_c:
        res["note"] = res.get("note", "") + (" worker failed: " + (cp.stdout + cp.stderr)[-300:] if cp.returncode else "")
        res["rows"] = [{"i": j["i"], "net": j["net"], "class": "NO-OVERLAY"} for j in jrows]
    else:
        w = json.loads((od / "worker.json").read_text())
        res["item0"] = w["item0"]
        okrows = [x for x in w["rows"] if x["status"] == "ok"]
        (od / "overlay.kicad_pcb").write_text(overlay_text(routed.read_text(), w.get("adds", [])))
        closed = close_rows(od / "job.json", od / "worker.json", od / "closed.json") if okrows else {}
        viol = []
        if okrows:
            rep2 = drc.run(od / "overlay.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]
            for v in rep2.get("violations") or []:
                if v.get("severity") == "error":
                    viol.append({"type": v.get("type"), "items": [x.get("uuid") for x in v.get("items", [])]})
        added = {x["i"]: set(x["added"]) for x in okrows}
        cl = classify_rows(list(added), added, viol, w["items"])
        netof = {j["i"]: j["net"] for j in jrows}
        for x in w["rows"]:
            row = {"i": x["i"], "net": netof[x["i"]]}
            if x["status"] != "ok":
                row["class"] = x["status"]
                row["why"] = x.get("why", "")
            else:
                c, bn, bi = cl[x["i"]]
                if c is None:
                    c = "FREE" if closed.get(x["i"]) else "STILL-OPEN"
                if c == "RULES":
                    row.update({"rules_types": bn, "also_taken_items": bi, "blocker_nets": sorted({w["items"][u][1] for u in bi}),
                                "blocker_items": bi})
                else:
                    row.update({"blocker_nets": bn, "blocker_items": bi})
                row.update({"class": c, "path_len": x["path_len"], "path_vias": x["path_vias"]})
            res["rows"].append(row)
    res["seconds"] = round(time.time() - t0)
    (od / "rows.json").write_text(json.dumps(res))
    cnt = collections.Counter(r["class"] for r in res["rows"])
    print(json.dumps({"board": board, "rows": len(res["rows"]), "item0_c": ok_c, "classes": dict(cnt), "s": res["seconds"],
                      "note": res.get("note", "")[:100]}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--all-a" in a:
        cnt = collections.Counter(r[1] for r in (ln.split("\t") for ln in (SRC / "conn.tsv").read_text().splitlines()[1:])
                                  if r[0] == "A" and r[6] == "SAME-RULES")
        for b, _ in cnt.most_common():
            if "--keep" not in a or not (OUT / b / "rows.json").exists():
                one_board(b, "A")
    if "--board" in a:
        one_board(a[a.index("--board") + 1], a[a.index("--part") + 1] if "--part" in a else "A")
