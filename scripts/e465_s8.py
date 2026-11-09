"""E465 s8: legalize alone on saved 01-import, unlocked vs ribbon-locked. Writes runs/builder/e465/s8.json"""
import json, shutil, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from eval import drc, geom, sexpr, metrics
from router.fr_keepout import legalize as L
W = R / "runs/builder/e465/s7/work/e465"
O = R / "runs/builder/e465/s8"; O.mkdir(exist_ok=True)
inp = W / "input.kicad_pcb"
keys = set()
for s in json.load(open(R / "data/trunks-e465/karabas.json"))["segments"]:
    a, b = tuple(round(v, 3) for v in s["a"]), tuple(round(v, 3) for v in s["b"])
    keys.add((s["layer"], min(a, b), max(a, b)))


def run(name, lock):
    b = O / (name + ".kicad_pcb"); shutil.copy(W / "stages/01-import.kicad_pcb", b)
    base = L._uuids(sexpr.parse_file(inp)); L.LOCKED = set(keys) if lock else set()
    rows = collections.Counter(); hist = []; ribdel = 0
    for p in range(3):
        r = drc.run(b, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
        tree = sexpr.parse_file(b); routed = L._uuids(tree) - base
        rib = {u for c in tree if L.seg_key(c) in keys and (u := geom.uuid_of(c))}
        lk = L.locked_uuids(tree)
        bad = L.offenders(r["report"], routed, None, lk)
        for v in r["report"].get("violations") or []:
            if v.get("type") not in L.CONFLICT_TYPES:
                continue
            its = v.get("items") or []
            if not any(i.get("uuid") in rib for i in its):
                continue

            def kind(i):
                u = i.get("uuid")
                if u in rib: return "ribbon"
                if u in routed: return "routed"
                return "pad" if "pad" in (i.get("description") or "").lower() else "input"
            oth = sorted({kind(i) for i in its if i.get("uuid") not in rib})
            k = "+".join(oth) if oth else ("ribbon-only" if len(its) > 1 else "single")
            rows[(p, v["type"], k)] += 1
        hist.append({"errors": r["errors"], "shorts": r["shorts"], "del": len(bad), "del_ribbon": len(bad & rib)})
        ribdel += len(bad & rib)
        if not bad: break
        tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad)]
        b.write_text(sexpr.dump(tree))
    r = drc.run(b, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    types = collections.Counter(v["type"] for v in r["report"].get("violations") or [] if v.get("type") in L.CONFLICT_TYPES)
    return {"hist": hist, "ribbon_deleted": ribdel, "final_conflicts": dict(types), "final_errors": r["errors"],
            "final_shorts": r["shorts"], "pairs": {"%d|%s|%s" % k: v for k, v in sorted(rows.items())}}


out = {n: run(n, n == "locked") for n in ("unlocked", "locked")}
json.dump(out, open(R / "runs/builder/e465/s8.json", "w"), indent=1)
for n, o in out.items():
    print(n, o["hist"], o["ribbon_deleted"], o["final_conflicts"])
