"""E376 step 1: designer pair table. Row = candidate net pair (pins within K neighbours at both ends, same two parts) on a board.
Features: pitches, order at the pair and the part pair, two-row ends, part types, net-name pattern, distance, rule flag (the
adjacent-pin finder find_bundles puts both nets next to each other in one bundle). Label = designer side-by-side mm of the pair
(mean of both directions, tools/autopsy.py _side_by_side). Train boards = E372 ok boards minus the 27 dev lay boards (E371 table).
Writes runs/builder/e376/pairs_train.csv, pairs_dev.csv, summary.json."""
import csv, json, math, re, sys, importlib.util
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/builder/e376"
K = 3
FIELDS = ["board", "net1", "net2", "pa", "pb", "pitch_a", "pitch_b", "order_pair", "order_part", "two_row_a", "two_row_b",
          "cross_row_a", "cross_row_b", "type_a", "type_b", "name_adj", "name_same_stem", "dist", "rank_a", "rank_b",
          "n_conn", "part_pins_a", "part_pins_b", "rule", "label"]


def ap():
    sp = importlib.util.spec_from_file_location("autopsy_e376", ROOT / "tools/autopsy.py")
    A = importlib.util.module_from_spec(sp); sys.modules["autopsy_e376"] = A; sp.loader.exec_module(A)
    return A


def rows_of(pts, A):
    """two-row info of a part: (is_two_row, row index function) from its pad centres."""
    if len(pts) < 6:
        return False, (lambda p: 0)
    ux, uy = A._axis(pts)
    vals = [-p[0] * uy + p[1] * ux for p in pts]
    keys = sorted({round(v, 1) for v in vals})
    cl = []
    for k in keys:
        if not cl or k - cl[-1][-1] > 0.5:
            cl.append([k])
        else:
            cl[-1].append(k)
    cen = [sum(c) / len(c) for c in cl]
    return len(cl) == 2, (lambda p: min(range(len(cen)), key=lambda i: abs(-p[0] * uy + p[1] * ux - cen[i])))


def stem(n):
    m = re.match(r"^(.*?)(\d+)$", n or "")
    return (m.group(1), int(m.group(2))) if m else (n, None)


def spearman_sign(xs, ys):
    n = len(xs)
    if n < 3:
        return "same"
    def rk(v):
        o = sorted(range(n), key=lambda i: v[i]); r = [0] * n
        for p, i in enumerate(o):
            r[i] = p
        return r
    a, b = rk(xs), rk(ys)
    ma = (n - 1) / 2
    num = sum((a[i] - ma) * (b[i] - ma) for i in range(n)); den = sum((a[i] - ma) ** 2 for i in range(n)) or 1
    rho = num / den
    return "same" if rho > 0.8 else "mirrored" if rho < -0.8 else "mixed"


def board(b):
    try:
        A = ap()
        inp = Path.home() / "pcb-data/pcbench" / b / "unrouted.kicad_pcb"
        wd = ROOT / "runs/builder/e372/work" / b / "BO8" / "input.kicad_pcb"
        if wd.exists():
            inp = wd
        des = A._designer(ROOT, "pcbench__" + b) or A._designer(ROOT, b)
        if des is None:
            return [dict(board=b, err="no designer")]
        bi = A.parse_board(inp); seg = A.ratsnest(bi, max_pads=5000)
        d = A.parse_board(des); by = A._segs_by_net(d)
        if not by:
            return [dict(board=b, err="no designer copper")]
        owners = A._pad_owners(str(inp)); parts = A._parts(str(inp))
        pitch, tworow = {}, {}
        bundles = A.find_bundles(bi, str(inp), seg)
        inb = {}   # (net1,net2) adjacent in a bundle
        for bd in bundles:
            for i in range(len(bd["nets"]) - 1):
                inb[frozenset((bd["nets"][i], bd["nets"][i + 1]))] = 1
        pp = {}
        for s in seg:
            oa, ob = A._near(owners, s[0], s[1]), A._near(owners, s[2], s[3])
            nm = bi["nets"][s[4]]
            if not oa or not ob or oa[2] == ob[2] or not nm or A._is_power(nm):
                continue
            key = tuple(sorted((oa[2], ob[2])))
            ea, eb = ((s[0], s[1]), (s[2], s[3])) if oa[2] == key[0] else ((s[2], s[3]), (s[0], s[1]))
            pp.setdefault(key, []).append((ea, eb, nm))
        out = []
        for (ra, rb), items in pp.items():
            if len(items) < 2 or len(items) > 400:
                continue
            for r in (ra, rb):
                if r not in pitch:
                    pitch[r] = A._pitch(parts.get(r) or []); tworow[r] = rows_of(parts.get(r) or [], A)
            ua = A._axis([it[0] for it in items]); ub = A._axis([it[1] for it in items])
            pa_ = [it[0][0] * ua[0] + it[0][1] * ua[1] for it in items]; pb_ = [it[1][0] * ub[0] + it[1][1] * ub[1] for it in items]
            order_part = spearman_sign(pa_, pb_)
            n = len(items)
            nbr = []
            for end in (0, 1):
                nb = []
                for i in range(n):
                    ds = sorted((math.hypot(items[i][end][0] - items[j][end][0], items[i][end][1] - items[j][end][1]), j)
                                for j in range(n) if j != i and items[j][2] != items[i][2])
                    nb.append({j: r + 1 for r, (_, j) in enumerate(ds[:K])})
                nbr.append(nb)
            seen = set()
            for i in range(n):
                for j, rka in nbr[0][i].items():
                    rkb = nbr[1][i].get(j)
                    if rkb is None:
                        continue
                    k = (min(i, j), max(i, j))
                    n1, n2 = items[k[0]][2], items[k[1]][2]
                    if k in seen or n1 == n2 or frozenset((n1, n2)) in seen:
                        continue
                    seen.add(k); seen.add(frozenset((n1, n2)))
                    I, J = items[k[0]], items[k[1]]
                    da = (J[0][0] - I[0][0], J[0][1] - I[0][1]); db = (J[1][0] - I[1][0], J[1][1] - I[1][1])
                    dot = da[0] * db[0] + da[1] * db[1]
                    order_pair = "same" if dot > 0 else "mirrored"
                    m = min(pitch[ra], pitch[rb])
                    lab = 0.5 * (A._side_by_side(by.get(n1), by.get(n2), pitch=m) + A._side_by_side(by.get(n2), by.get(n1), pitch=m))
                    s1, s2 = stem(n1), stem(n2)
                    ra_row = [tworow[ra][1](I[0]) != tworow[ra][1](J[0]), tworow[rb][1](I[1]) != tworow[rb][1](J[1])]
                    out.append(dict(board=b, net1=n1, net2=n2, pa=ra, pb=rb, pitch_a=round(pitch[ra], 3), pitch_b=round(pitch[rb], 3),
                                    order_pair=order_pair, order_part=order_part, two_row_a=int(tworow[ra][0]), two_row_b=int(tworow[rb][0]),
                                    cross_row_a=int(ra_row[0]), cross_row_b=int(ra_row[1]), type_a=re.sub(r"\d+", "", ra), type_b=re.sub(r"\d+", "", rb),
                                    name_adj=int(s1[0] == s2[0] and s1[1] is not None and s2[1] is not None and abs(s1[1] - s2[1]) == 1),
                                    name_same_stem=int(s1[0] == s2[0] and s1[0] != ""), dist=round(math.hypot(I[0][0] - I[1][0], I[0][1] - I[1][1]), 2),
                                    rank_a=rka, rank_b=rkb, n_conn=n, part_pins_a=len(parts.get(ra) or []), part_pins_b=len(parts.get(rb) or []),
                                    rule=int(frozenset((n1, n2)) in inb), label=round(lab, 2)))
        return out or [dict(board=b, err="no candidate pairs")]
    except Exception as ex:
        return [dict(board=b, err=f"{type(ex).__name__}: {str(ex)[:100]}")]


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)


def cover(rows, pred):
    """designer mm on rows with pred / all designer mm of the candidate rows (note: only the candidate pairs' mm)."""
    tot = sum(r["label"] for r in rows)
    sel = sum(r["label"] for r in rows if pred(r))
    return round(sel / tot, 4) if tot else None


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    dev = sorted({json.loads(l)["board"] for l in open(ROOT / "runs/builder/e371/table.jsonl")})
    ok = [json.loads(l)["board"] for l in open(ROOT / "runs/builder/e372/boards.jsonl")]
    ok = [json.loads(l) for l in open(ROOT / "runs/builder/e372/boards.jsonl")]
    train = sorted({r["board"] for r in ok if r.get("status") == "ok"} - set(dev))
    res = {}
    errs = {}
    for name, bl in (("train", train), ("dev", dev)):
        rows = []
        with Pool(6) as p:
            for rs in p.imap_unordered(board, bl):
                for r in rs:
                    if "err" in r:
                        errs.setdefault(name, []).append(r["board"] + ": " + r["err"])
                    else:
                        rows.append(r)
        write(OUT / f"pairs_{name}.csv", rows)
        bs = {r["board"] for r in rows}
        tworow = lambda r: r["two_row_a"] or r["two_row_b"]
        mixed = lambda r: r["order_part"] == "mixed"
        res[name] = dict(boards_asked=len(bl), boards=len(bs), rows=len(rows), label_mm=round(sum(r["label"] for r in rows), 1),
                         rule_rows=sum(r["rule"] for r in rows),
                         rule_coverage=cover(rows, lambda r: r["rule"]),
                         rule_coverage_two_row=cover([r for r in rows if tworow(r)], lambda r: r["rule"]),
                         rule_coverage_mixed=cover([r for r in rows if mixed(r)], lambda r: r["rule"]),
                         rows_two_row=sum(1 for r in rows if tworow(r)), rows_mixed=sum(1 for r in rows if mixed(r)),
                         mm_two_row=round(sum(r["label"] for r in rows if tworow(r)), 1), mm_mixed=round(sum(r["label"] for r in rows if mixed(r)), 1),
                         errors=len(errs.get(name, [])))
    res["error_sample"] = {k: v[:5] for k, v in errs.items()}
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["train"])); print(json.dumps(res["dev"]))
