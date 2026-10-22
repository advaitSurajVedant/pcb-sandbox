"""pcb-g1np: Referee gain-rule M (median over the domain) for: viapass (as run), G2, G1. Writes part0.md / part1.md."""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/tidy-small-r3"
cache = {r["board"]: r for r in json.loads((OUT / "cache.json").read_text())}
num = [json.loads(l) for l in (ROOT / "runs/referee/pcb-932l/numbers.jsonl").read_text().splitlines()]
by = {}
for r in num:
    by.setdefault(r["board"][9:], {})[r["side"]] = r
V1 = ROOT / "runs/builder/tidy-small-v1"
on_clean = {}
for s in ("step4", "step7"):
    for r in json.loads((V1 / s / "score.json").read_text()):
        on_clean[r["board"]] = r["on_clean"]
CH = {"m5_side_by_side": 0.0, "m3_bends_per_10mm": 0.0012, "m6_bundles": 0.0}
VIA = "m1_vias_per_net"


def dist(x, d, k):
    return max(0.0, x - d) if k == VIA else abs(x - d)


def evaluate(pick):
    """pick(board_cache, off_r1) -> (nums, clean). Returns per-number stats and lost boards."""
    dom, lost, acted = [], [], 0
    ch = {k: {} for k in list(CH) + [VIA]}
    for b, c in cache.items():
        o = by[b]
        offclean = all(o[s]["clean"] for s in ("r1", "r2", "r3"))
        if not offclean:
            continue
        nums, clean, act = pick(c, o["r1"])
        acted += act
        if not clean:
            lost.append(b)
            continue
        dom.append(b)
        for k in ch:
            off = statistics.median(o[s][k] for s in ("r1", "r2", "r3"))
            ch[k][b] = dist(off, o["designer"][k], k) - dist(nums[k], o["designer"][k], k)
    res = {}
    for k, v in ch.items():
        fl = CH.get(k, 0.0)
        m = statistics.median(v.values())
        res[k] = {"M": round(m, 6), "closer": sum(x > fl + 1e-9 for x in v.values()),
                  "further": sum(x < -fl - 1e-9 for x in v.values()),
                  "state": "closer" if m > fl + 1e-9 else "worse" if m < -fl - 1e-9 else "even"}
    return {"n": len(dom), "acted": acted, "lost": lost, "res": res}


def first_nums(c, r1):
    return c["kept_nums"] if c["log"].get("kept") != "second" else r1


def kept_pick(c, r1):  # the via pass as run
    return c["kept_nums"], on_clean[c["board"]], int(c["log"].get("kept") == "second")


def gate(kind):
    def pick(c, r1):
        f = first_nums(c, r1)
        lg = c["log"]
        if "v2_nums" not in c or "vias_first" not in lg:
            return f, True if c["log"].get("kept") != "second" else on_clean[c["board"]], 0
        ok = c["v2_clean"] and lg["vias_second"] <= lg["vias_first"]
        if kind == "G1":
            ok = ok and c["v2_nums"]["m3_bends_per_10mm"] <= f["m3_bends_per_10mm"] + 1e-9
        if ok:
            return c["v2_nums"], True, int(c["v2_nums"] != f)
        return f, (on_clean[c["board"]] if lg.get("kept") != "second" else True), 0
    return pick


def fmt(name, e):
    r = e["res"]
    s = "%s: n=%d acted=%d lost=%s" % (name, e["n"], e["acted"], e["lost"])
    for k, v in r.items():
        s += "\n  %s M=%s closer|further=%d|%d %s" % (k, v["M"], v["closer"], v["further"], v["state"])
    return s


def verdict(e):
    st = [e["res"][k]["state"] for k in CH]
    return st.count("closer") >= 2 and "worse" not in st and not e["lost"]


p0 = evaluate(kept_pick)
(OUT / "part0.md").write_text("# part0: via pass as run, Referee median rule (builder, informational)\n\n" + fmt("viapass", p0)
                              + "\npass=%s\n" % verdict(p0))
g2, g1 = evaluate(gate("G2")), evaluate(gate("G1"))
(OUT / "part1.md").write_text("# part1: gates on stored second passes (builder, informational)\n\n" + fmt("G2", g2) + "\npass=%s\n\n"
                              % verdict(g2) + fmt("G1", g1) + "\npass=%s\n" % verdict(g1))
print((OUT / "part0.md").read_text())
print((OUT / "part1.md").read_text())
