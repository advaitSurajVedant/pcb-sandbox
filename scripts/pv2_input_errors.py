"""pcb-uls7: errors and shorts already in the placed board (p0_drc.json) vs routed, place-v2, stored files only.
Writes runs/builder/pv2-input-errors/{table.tsv,pairs.tsv,lists.json,summary.json}. Informational. Prints <=20 lines.
Nets are read from the DRC item descriptions ("... [NET] of ..."), a trace of eval.metrics.count_shorts."""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ["placement-v4-place-v2-e7-r1", "placement-v4-place-v2-e7-r2",
        "grid-place-v2-e7-aa1", "grid-place-v2-e7-aa2b", "grid-place-v2-e7-aa3b"]
REL = ROOT / "runs/referee/place-v2-release/drc"
OUT = ROOT / "runs/builder/pv2-input-errors"
OUT.mkdir(parents=True, exist_ok=True)
SHORT = {"shorting_items", "tracks_crossing"}
ACT = re.compile(r"actual (-?[0-9]+(?:\.[0-9]+)?) mm")
NET = re.compile(r"\[([^\]]*)\]")


def errs(rep):
    return [v for v in rep.get("violations") or [] if v.get("severity") == "error"]


def key(v):
    return (v["type"], tuple(sorted(i.get("uuid") or "" for i in v.get("items") or [])))


def dkey(v):
    return (v["type"], tuple(sorted(i.get("description", "") for i in v.get("items") or [])))


def net_of(it):
    m = NET.search(it.get("description", ""))
    if not m:
        return ""
    return "" if m.group(1) == "<no net>" else m.group(1)


def t1_trace(rep):
    """list of (kind, violation) counted by count_shorts; kind in direct / bridge:<uuid>."""
    direct, touched = [], defaultdict(lambda: [set(), []])
    for v in rep.get("violations") or []:
        t = v.get("type")
        if (t not in SHORT and t != "clearance") or v.get("severity") == "exclusion" or v.get("excluded"):
            continue
        items = v.get("items") or []
        ns = [net_of(i) for i in items]
        if t == "clearance":
            m = ACT.search(v.get("description") or "")
            if (m is not None and float(m.group(1)) > 0) or len(items) != 2 or None in ns:
                continue
        elif len(items) != 2 or None in ns:
            direct.append(("fail-closed", v))
            continue
        a, b = ns
        if a and b:
            if a != b:
                direct.append(("net-net", v))
        elif a or b:
            k = items[0 if not a else 1]
            touched[k["uuid"]][0].add(a or b)
            touched[k["uuid"]][1].append(v)
    br = [("bridge", v) for u, (s, vs) in touched.items() if len(s) > 1 for v in vs]
    return direct, br, touched


def clean(x):
    return " ".join(str(x).split())


def load(p):
    return json.loads(Path(p).read_text()) if Path(p).is_file() else None


def main():
    tsv = ["run\tboard\tP0_ok\tT1\tT2\tclean\tp0_err\trouted_err\tp0_in_routed\tp0_types\trouted_types"]
    pairs = ["run\tboard\tsource\ttype\titem_a\tnet_a\titem_b\tnet_b\tclass\tcounted_in_T1"]
    per = defaultdict(dict)
    ref_cache = {}
    for run in RUNS:
        base = ROOT / "runs/eval" / run / "place-v2"
        rows = {}
        for ln in (base / "rows.jsonl").read_text().splitlines():
            r = json.loads(ln); rows[r["board"]] = r
        for bid, r in sorted(rows.items()):
            t = r.get("tiers") or {}
            p0 = load(base / bid / "p0_drc.json"); rt = load(base / bid / "routed_drc.json")
            pe = errs(p0) if p0 else []; re_ = errs(rt) if rt else []
            rk = {key(v) for v in re_}; rd = {dkey(v) for v in re_}
            still = [v for v in pe if key(v) in rk or dkey(v) in rd]
            # human-placed DRC (stored by the release): p0_reference.json
            if bid not in ref_cache:
                h = load(REL / bid / "p0_reference.json")
                ref_cache[bid] = ({key(v) for v in errs(h)}, {dkey(v) for v in errs(h)}) if h else None
            def cls_p0(v):
                c = ref_cache[bid]
                if c is None:
                    return "UNKNOWN"
                return "BOARD-OWN" if key(v) in c[0] or dkey(v) in c[1] else "PLACER-MADE"
            pt = Counter(v["type"] for v in pe); rtt = Counter(v["type"] for v in re_)
            tsv.append("\t".join(map(str, [run, bid, r.get("P0_ok"), t.get("T1_shorts"), t.get("T2_legal_completion"),
                                           t.get("clean_pass"), len(pe), len(re_), len(still),
                                           json.dumps(dict(pt), sort_keys=True), json.dumps(dict(rtt), sort_keys=True)])))
            d = {"P0_ok": r.get("P0_ok"), "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"),
                 "clean": t.get("clean_pass"), "p0_err": len(pe), "routed_err": len(re_), "still": len(still),
                 "still_classes": Counter(cls_p0(v) for v in still),
                 "routed_only_types": Counter(v["type"] for v in re_ if key(v) not in {key(x) for x in pe}
                                              and dkey(v) not in {dkey(x) for x in pe}),
                 "still_types": Counter(v["type"] for v in still)}
            per[run][bid] = d
            # pairs: boards with T1>0 or a shorting_items entry in any run -> collect later; store traces now
            has = (t.get("T1_shorts") or 0) > 0 or any(v["type"] == "shorting_items" for v in pe + re_) \
                or any(v["type"] == "shorting_items" for v in (rt or {}).get("violations", []))
            if has:
                p0keys = {key(v) for v in (p0 or {}).get("violations", [])} | {dkey(v) for v in (p0 or {}).get("violations", [])}
                direct, br, touched = t1_trace(rt or {})
                counted = {id(v) for _, v in direct + br}
                for src, rep in (("p0", p0), ("routed", rt)):
                    for v in (rep or {}).get("violations", []):
                        if v.get("severity") != "error" and v.get("type") not in SHORT:
                            continue
                        if v["type"] not in SHORT and v["type"] != "clearance":
                            continue
                        its = v.get("items") or []
                        if v["type"] == "clearance" and not any(not (net_of(i) or "") for i in its):
                            continue  # keep only netless-touching clearances
                        if len(its) < 1:
                            continue
                        a = its[0]; b = its[1] if len(its) > 1 else {}
                        if src == "p0":
                            c = cls_p0(v)
                        else:
                            c = ("ROUTER-MADE" if not (key(v) in p0keys or dkey(v) in p0keys) else cls_p0(v))
                        pairs.append("\t".join(clean(x) for x in [run, bid, src, v["type"], a.get("description", ""), net_of(a),
                                                          b.get("description", ""), net_of(b) if b else "", c,
                                                          id(v) in counted and src == "routed"]))
    (OUT / "table.tsv").write_text("\n".join(tsv) + "\n")
    (OUT / "pairs.tsv").write_text("\n".join(pairs) + "\n")
    (OUT / "per.json").write_text(json.dumps(per, indent=1, default=dict))
    print(len(tsv) - 1, "table lines;", len(pairs) - 1, "pair lines")


main()
