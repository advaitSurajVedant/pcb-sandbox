"""pcb-bouu: what the human's own routing has on the connections the pin (fr-keepout v21) leaves open.

Informational, routes nothing. Run: uv run python scripts/open_conn_human.py [--part A|B|AB]
Output: runs/builder/open-conn-human/{conn.tsv,boards.tsv,summary.json}; per-board caches in cache/.
"""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")

OUT = Path("runs/builder/open-conn-human")
FIX = Path("runs/fixtures")
EVAL = Path("runs/eval")
POOL = Path("runs/builder/pool-ref-route")
CLASSES = ["NO-REFERENCE", "HUMAN-OPEN", "ZONE-NET", "NARROWER", "SAME-RULES"]
NARROW_TOL = 0.001

PAD_RE = re.compile(r"^(?:SMD |PTH |NPTH |Through-hole |Edge )?[Pp]ad (\S+) \[(.*)\] of (\S+)")
NET_RE = re.compile(r"\[(.*)\]")


# ---------------------------------------------------------------- parsing of a board (human, input, routed)
def _s(x):
    return str(x) if not isinstance(x, list) else ""


def nn(name):
    """Normalise a net name: KiCad 9 writes ~{X} where older files write ~X."""
    return (name or "").replace("{", "").replace("}", "")


def board_facts(tree):
    """Facts of a parsed .kicad_pcb tree: nets, pads, zones, min track width per net, layers, zone count."""
    from eval import sexpr as sx

    nets = {}
    for n in sx.children(tree, "net"):
        if len(n) >= 3:
            nets[_s(n[1])] = nn(_s(n[2]))
    pads = {}
    for fp in [c for c in tree[1:] if isinstance(c, list) and sx.head(c) in ("footprint", "module")]:
        ref = None
        for t in sx.children(fp, "fp_text"):
            if _s(t[1]) == "reference" and len(t) > 2:
                ref = _s(t[2])
        for t in sx.children(fp, "property"):
            if len(t) > 2 and _s(t[1]) == "Reference":
                ref = _s(t[2])
        for p in sx.children(fp, "pad"):
            n = sx.find(p, "net")
            name = nn(_s(n[2])) if n is not None and len(n) > 2 else (nets.get(_s(n[1]), "") if n is not None else "")
            pads[(ref, _s(p[1]))] = name
    cu_names = set()
    lt = sx.find(tree, "layers")
    for ent in (lt[1:] if lt else []):
        if isinstance(ent, list) and len(ent) >= 3 and _s(ent[2]) and _s(ent[-1]) in ("signal", "power", "mixed", "jumper"):
            cu_names.add(_s(ent[1]))
    zones = []
    layers = set()
    nzone = 0
    for z in sx.children(tree, "zone"):
        if sx.find(z, "keepout") is not None:
            continue
        nzone += 1
        zl = []
        for k in ("layer", "layers"):
            for nd in sx.children(z, k):
                zl += [_s(v) for v in nd[1:] if not isinstance(v, list)]
        n = sx.find(z, "net_name")
        name = nn(_s(n[1])) if n is not None and len(n) > 1 else None
        if name is None:
            n = sx.find(z, "net")
            name = nets.get(_s(n[1]), "") if n is not None and len(n) > 1 else ""
        cu = [x for x in zl if x in cu_names or x.endswith(".Cu")]
        layers.update(cu)
        zones.append((name, cu))
    minw = {}
    for kind in ("segment", "arc"):
        for sgm in sx.children(tree, kind):
            w = sx.find(sgm, "width")
            n = sx.find(sgm, "net")
            ly = sx.find(sgm, "layer")
            if w is None or n is None:
                continue
            name = nets.get(_s(n[1]), _s(n[1]))
            try:
                wv = float(w[1])
            except (TypeError, ValueError):
                continue
            minw[name] = min(minw.get(name, 9e9), wv)
            if ly is not None:
                layers.add(_s(ly[1]))
    return {"nets": set(nets.values()), "pads": pads, "zones": zones, "minw": minw, "layers": layers, "nzone": nzone}


def load_facts(path):
    from eval import sexpr as sx

    return board_facts(sx.parse_file(path))


def dsn_widths(dsn_path):
    """net -> router track width in mm, from the net class rules of a Freerouting .dsn (resolution um)."""
    text = Path(dsn_path).read_text(errors="replace")
    out = {}
    unit = 1.0
    m = re.search(r"\(unit\s+(\w+)\)", text)
    if m and m.group(1) == "um":
        unit = 0.001
    elif m and m.group(1) == "mm":
        unit = 1.0
    for cm in re.finditer(r"\(class\s+(?:\"[^\"]+\"|\S+)\s+(.*?)\(circuit.*?\(rule\s*\(width\s+([0-9.]+)\)", text, re.S):
        w = float(cm.group(2)) * unit
        for tok in re.findall(r"\"([^\"]*)\"|([^\s()\"]+)", cm.group(1)):
            name = nn(tok[0] or tok[1])
            if name:
                out[name] = w
    return out


def parse_item(desc):
    """('pad', ref, num, net) or ('other', None, None, net) from a DRC item description."""
    m = PAD_RE.match(desc or "")
    if m:
        return ("pad", m.group(3), m.group(1), nn(m.group(2)))
    n = NET_RE.search(desc or "")
    return ("other", None, None, nn(n.group(1)) if n else "")


def open_pairs(report):
    """List of (item_a, item_b) parsed, for each unconnected item of a DRC report."""
    out = []
    for u in report.get("unconnected_items") or []:
        its = u.get("items", [])
        if len(its) != 2:
            continue
        out.append((parse_item(its[0].get("description")), parse_item(its[1].get("description"))))
    return out


def human_open_sets(pairs):
    pp, pads, nets = set(), set(), set()
    for a, b in pairs:
        for it in (a, b):
            nets.add(it[3])
            if it[0] == "pad":
                pads.add((it[1], it[2]))
        if a[0] == "pad" and b[0] == "pad":
            pp.add(frozenset([(a[1], a[2]), (b[1], b[2])]))
    return {"pairs": pp, "pads": pads, "nets": nets}


def classify(a, b, human, hopen, widths):
    """Class of one open connection (items a, b from parse_item) against the human board's facts.

    human: board_facts of the human's board or None; hopen: human_open_sets or None (not read);
    widths: net -> router width (mm). First match: NO-REFERENCE, HUMAN-OPEN, ZONE-NET, NARROWER, SAME-RULES.
    """
    net = a[3] or b[3]
    if human is None or not net or net not in human["nets"]:
        return "NO-REFERENCE"
    for it in (a, b):
        if it[0] == "pad" and (it[1], it[2]) not in human["pads"]:
            return "NO-REFERENCE"
    if hopen is not None:
        if a[0] == "pad" and b[0] == "pad":
            pair = frozenset([(a[1], a[2]), (b[1], b[2])])
            if pair in hopen["pairs"] or (a[1], a[2]) in hopen["pads"] or (b[1], b[2]) in hopen["pads"]:
                return "HUMAN-OPEN"
        elif net in hopen["nets"]:
            return "HUMAN-OPEN"
    if any(zn == net for zn, _ in human["zones"]):
        return "ZONE-NET"
    hw = human["minw"].get(net)
    rw = widths.get(net)
    if hw is not None and rw is not None and hw < rw - NARROW_TOL:
        return "NARROWER"
    return "SAME-RULES"


# ---------------------------------------------------------------- DRC with a per-file cache
def drc_pairs(routed, rules_from, cache_key):
    from eval import drc, metrics

    CD = OUT / "cache"
    CD.mkdir(parents=True, exist_ok=True)
    cf = CD / (cache_key + ".json")
    if cf.exists():
        d = json.loads(cf.read_text())
        d["pairs"] = [[[x[0], x[1], x[2], nn(x[3])] for x in pr] for pr in d["pairs"]]
        return d
    try:
        rep = drc.run(Path(routed), rules_from=Path(rules_from), severity_overrides=metrics.POLICY, return_report=True)["report"]
        data = {"ok": True, "pairs": open_pairs(rep)}
    except Exception as e:  # noqa: BLE001
        data = {"ok": False, "err": str(e)[:200], "pairs": []}
    cf.write_text(json.dumps(data))
    return data


def part_a_boards():
    rows = {}
    for n in (1, 2, 3):
        d = EVAL / f"fr-keepout@v21-e7-c{n}" / "dev-v2"
        for line in (d / "results.jsonl").read_text().splitlines():
            r = json.loads(line)
            t = r["tiers"]
            rows.setdefault(r["board"], {})[f"c{n}"] = (t["T2_legal_completion"], t["detail"]["required"], t["detail"]["unconnected_legal"])
    return {b: v for b, v in rows.items() if any(x[0] is not None and x[0] < 1 for x in v.values())}


def part_b_boards():
    out = {}
    lines = (POOL / "table.tsv").read_text().splitlines()
    hdr = lines[0].split("\t")
    for ln in lines[1:]:
        r = dict(zip(hdr, ln.split("\t")))
        if r.get("reading") == "ROUTER-BOUND":
            out[r["board"]] = r
    return out


def human_for(pool_name, hcache):
    if pool_name in hcache:
        return hcache[pool_name]
    raw = FIX / pool_name / "raw.kicad_pcb"
    if not raw.exists():
        hcache[pool_name] = (None, None)
        return hcache[pool_name]
    facts = load_facts(raw)
    d = drc_pairs(raw, raw, "human__" + pool_name)
    hopen = human_open_sets(d["pairs"]) if d["ok"] else None
    hcache[pool_name] = (facts, hopen)
    return hcache[pool_name]


def run(parts, limit=None):
    OUT.mkdir(parents=True, exist_ok=True)
    conn_rows, board_rows = [], []
    hcache = {}
    done = 0
    todo = []
    if "A" in parts:
        for b, v in sorted(part_a_boards().items()):
            todo.append(("A", b, b.replace("pcbench__", "", 1), v))
    if "B" in parts:
        for b, r in sorted(part_b_boards().items()):
            todo.append(("B", b, b, r))
    for part, board, pool, info in todo:
        if limit and done >= limit:
            break
        done += 1
        human, hopen = human_for(pool, hcache)
        runs = ("c1", "c2", "c3") if part == "A" else ("r1", "r2")
        open_per_run, first = {}, None
        for rn in runs:
            if part == "A":
                base = EVAL / f"fr-keepout@v21-e7-{rn}" / "dev-v2" / board / "s0"
                routed, inp = base / "routed.kicad_pcb", base / "input.kicad_pcb"
                dsn = base / "fr-work" / "board.dsn"
                flog = base / "fr-work" / "freerouting.log"
            else:
                base = POOL / board / rn / "wd"
                routed, inp = base / "routed.kicad_pcb", base / "placed.kicad_pcb"
                dsn = base / "fr-work" / "board.dsn"
                flog = base / "fr-work" / "freerouting.log"
            if not routed.exists():
                open_per_run[rn] = None
                continue
            d = drc_pairs(routed, inp, f"{part}__{board}__{rn}")
            open_per_run[rn] = len(d["pairs"]) if d["ok"] else None
            if first is None and d["ok"]:
                first = (rn, d["pairs"], dsn, flog, routed, inp)
        counts = collections.Counter()
        zin = zrt = None
        zhum = human["nzone"] if human else None
        layers_h = sorted(human["layers"]) if human else []
        layers_r = []
        stop = ""
        if first:
            rn, pairs, dsn, flog, routed, inp = first
            widths = dsn_widths(dsn) if dsn.exists() else {}
            for a, b in pairs:
                c = classify(a, b, human, hopen, widths)
                counts[c] += 1
                conn_rows.append([part, board, rn, a[3] or b[3], f"{a[1]}.{a[2]}" if a[0] == "pad" else "(non-pad)",
                                  f"{b[1]}.{b[2]}" if b[0] == "pad" else "(non-pad)", c])
            try:
                zin = load_facts(inp)["nzone"]
                rf = load_facts(routed)
                zrt, layers_r = rf["nzone"], sorted(rf["layers"])
            except Exception:  # noqa: BLE001
                pass
            if flog.exists():
                tail = [x for x in flog.read_text(errors="replace").splitlines() if x.strip()][-1:]
                stop = tail[0][:160] if tail else ""
        if part == "A":
            conns = max((v[1] for v in info.values()), default="")
        else:
            conns = info.get("connections", "")
        board_rows.append({"part": part, "board": board, "ref_p0": info.get("ref_p0", "") if part == "B" else "",
                           "connections": conns, "open_per_run": json.dumps(open_per_run),
                           "classes": json.dumps(dict(counts)), "zones_input": zin, "zones_routed": zrt,
                           "zones_human": zhum, "layers_human": ",".join(layers_h), "layers_routed": ",".join(layers_r),
                           "human_drc": "read" if hopen is not None else "not read", "fr_log_end": stop})
    with open(OUT / "conn.tsv", "w") as f:
        f.write("part\tboard\trun\tnet\tpad_a\tpad_b\tclass\n")
        for r in conn_rows:
            f.write("\t".join(map(str, r)) + "\n")
    cols = ["part", "board", "ref_p0", "connections", "open_per_run", "classes", "zones_input", "zones_routed",
            "zones_human", "layers_human", "layers_routed", "human_drc", "fr_log_end"]
    with open(OUT / "boards.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in board_rows:
            f.write("\t".join(str(r[c]) for c in cols) + "\n")
    return conn_rows, board_rows


def summarize():
    conn = [ln.split("\t") for ln in (OUT / "conn.tsv").read_text().splitlines()[1:]]
    brd = [ln.split("\t") for ln in (OUT / "boards.tsv").read_text().splitlines()[1:]]
    res = {}
    for part in ("A", "B"):
        rows = [r for r in conn if r[0] == part]
        boards = [r for r in brd if r[0] == part]
        N, B = len(rows), len(boards)
        per = {}
        for c in CLASSES:
            rs = [r for r in rows if r[6] == c]
            per[c] = {"n": len(rs), "boards": len({r[1] for r in rs})}
        word = "NO SINGLE CLUSTER"
        for c, w in (("ZONE-NET", "CLUSTER ZONE"), ("NARROWER", "CLUSTER NARROWER")):
            if N and per[c]["n"] * 2 >= N and per[c]["boards"] * 2 >= B:
                word = w
        if N == 0 or per["NO-REFERENCE"]["n"] * 2 > N:
            word = "NOT MEASURED"
        res[part] = {"N": N, "B": B, "classes": per, "word": word}
        if part == "A":
            reach = {}
            for c in CLASSES:
                s = 0.0
                for b in boards:
                    cc = json.loads(b[5])
                    tot = float(b[3]) if b[3] else 0
                    if tot:
                        s += cc.get(c, 0) / tot
                reach[c] = round(s / 56, 5)
            res[part]["reach_over_56"] = reach
        else:
            res[part]["ref_p0_pass_boards"] = sorted(b[1] for b in boards if b[2] == "pass")
            res[part]["ref_p0_fail_boards"] = sorted(b[1] for b in boards if b[2] != "pass")
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    for p in ("A", "B"):
        r = res[p]
        print(p, r["N"], r["B"], {c: (v["n"], v["boards"]) for c, v in r["classes"].items()}, r["word"])


if __name__ == "__main__":
    args = sys.argv[1:]
    parts = "AB"
    if "--part" in args:
        parts = args[args.index("--part") + 1]
    if "--summary" in args:
        summarize()
    else:
        lim = int(args[args.index("--limit") + 1]) if "--limit" in args else None
        c, b = run(parts, lim)
        print(len(c), "connections", len(b), "boards")
