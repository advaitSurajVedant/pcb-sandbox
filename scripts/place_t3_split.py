"""pcb-9d1: split the T3 items of the place-v1 reference run (v21, e6) into classes a/b/c/d.
usage: python3 scripts/place_t3_split.py  -> runs/builder/place-t3-split/{table.tsv,summary.json}; one JSON line.
Reads only files (runs/eval/place-v1-reference-v21-e6/place-v1, data/boards/placement, runs/builder/c6x/screen.jsonl).
Counted like the scorer (eval/metrics.py _error_count): severity error or excluded, not ENV_TYPES, not unconnected_items.
Classes of each routed item: a same item in p0_drc.json, one footprint; b same item in p0, two footprints, split ff/wf
(fixed-fixed vs with a free part); c not in p0 and one item is a track/via/zone/arc; d the rest."""
import json
import re
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1]
D = R / "runs/eval/place-v1-reference-v21-e6/place-v1"
OUT = R / "runs/builder/place-t3-split"
ENV = {"lib_footprint_issues", "lib_footprint_mismatch", "unconnected_items"}
COPPER_ITEM = re.compile(r"^(Track|Via|Zone|Arc|Segment)\b", re.I)
REF = re.compile(r" of (\S+)(?: on |$)|^Footprint (\S+)")


def counted(v):
    return v.get("type") not in ENV and (v.get("severity") == "error" or v.get("severity") == "exclusion" or v.get("excluded"))


def ref(desc):
    m = REF.search(desc)
    return (m.group(1) or m.group(2)) if m else None


def key(v):
    return (v["type"], tuple(sorted(i["description"] for i in v.get("items") or [])))


def main():
    rows = {json.loads(x)["board"]: json.loads(x) for x in open(D / "rows.jsonl")}
    screen = {}
    for x in open(R / "runs/builder/c6x/screen.jsonl"):
        r = json.loads(x)
        screen[r["board"]] = r
    types = sorted({t for r in rows.values() for t in r["t3_kinds"]["by_type"]})
    out, never, router, rest, sums_ok, can = [], {}, [], {}, 0, 0
    keptn = 0
    for b, r in sorted(rows.items()):
        dropped = b == "anima_MotorDrive"
        t3 = r["tiers"]["T3_drc_errors"]
        p0 = json.load(open(D / b / "p0_drc.json"))["violations"]
        rt = json.load(open(D / b / "routed_drc.json"))["violations"]
        fx = {f["ref"] for f in json.load(open(R / "data/boards/placement" / b / "fixed.json"))["fixed"]}
        p0keys = Counter(key(v) for v in p0)
        p0n = Counter(v["type"] for v in p0 if counted(v))
        cls, per = Counter(), {t: Counter() for t in types}
        dlist = []
        for v in rt:
            if not counted(v):
                continue
            t = v["type"]
            items = [i["description"] for i in v.get("items") or []]
            k = key(v)
            if p0keys[k] > 0:
                p0keys[k] -= 1
                refs = {ref(d) for d in items}
                if len(refs) <= 1 and None not in refs:
                    c = "a"
                else:
                    c = "b_ff" if all(x in fx for x in refs if x) and None not in refs else "b_wf"
            elif any(COPPER_ITEM.match(d) for d in items):
                c = "c"
            else:
                c = "d"
                dlist.append({"type": t, "items": items})
            cls[c] += 1
            per[t][c] += 1
        # error-level types absent from the type list (own checks live in no DRC json)
        tot = sum(cls.values())
        ok = tot == t3
        sums_ok += ok
        nb = cls["a"] + cls["b_ff"]
        if not dropped:
            keptn += 1
            if nb:
                never[b] = {t: per[t]["a"] + per[t]["b_ff"] for t in types if per[t]["a"] + per[t]["b_ff"]}
            else:
                can += 1
            if cls["c"]:
                router.append(b)
            if cls["d"] or cls["b_wf"]:
                rest[b] = dlist[:3] + ([{"b_wf": cls["b_wf"]}] if cls["b_wf"] else [])
        s = screen.get(b, {})
        out.append({"board": b, "kept": "dropped" if dropped else "kept", "T3": t3, "a": cls["a"], "b_ff": cls["b_ff"],
                    "b_wf": cls["b_wf"], "c": cls["c"], "d": cls["d"], "sum_ok": int(ok),
                    "p0_by_type": json.dumps(dict(p0n), sort_keys=True),
                    "by_type_ab": json.dumps({t: per[t]["a"] + per[t]["b_ff"] + per[t]["b_wf"] for t in types if sum(per[t].values())}, sort_keys=True),
                    "input_errors": s.get("input_errors"), "all_errors": s.get("all_errors"),
                    "input_types": json.dumps(s.get("input_types"))})
    OUT.mkdir(parents=True, exist_ok=True)
    cols = list(out[0])
    with open(OUT / "table.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for o in out:
            f.write("\t".join(str(o[c]) for c in cols) + "\n")
    summ = {"types": types, "never_clean": never, "never_clean_n": len(never), "router_caused": router, "rest": rest,
            "can_be_clean": can, "kept": keptn, "sums_ok": sums_ok, "rows": len(out),
            "filter_cause": "see notes"}
    json.dump(summ, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps({k: summ[k] for k in ("never_clean_n", "can_be_clean", "kept", "sums_ok", "rows")} |
                     {"router": router, "rest_n": len(rest)}))


if __name__ == "__main__":
    main()
