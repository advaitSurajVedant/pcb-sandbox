"""pcb-mw8k: placement-v4 (placer only) on the 104 pool boards outside place-v1, P0 check, KiCad DRC; no routing.
usage: python3 scripts/pool_v2.py readme | run [BOARD ...] | table      (informational; resumable: row.json per board)
Outputs: runs/builder/pool-v2/{README.md (list), BOARD/{placed.kicad_pcb,drc.json,row.json}, table.tsv, summary.json}
Counted DRC items like the scorer (eval/metrics.py _error_count): severity error or excluded, not
lib_footprint_issues / lib_footprint_mismatch / unconnected_items."""
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
PL = R / "runs/builder/pl"
O = R / "runs/builder/pool-v2"
POOL = R / "runs/builder/placement-v3-pool/boards.jsonl"
CPUS = "8-15,24-31"
ENV = {"lib_footprint_issues", "lib_footprint_mismatch", "unconnected_items"}
MIN_FREE = 3
CONN = ("import pcbnew,sys,collections\n"
        "b=pcbnew.LoadBoard(sys.argv[1]);c=collections.Counter()\n"
        "for f in b.GetFootprints():\n"
        "    for p in f.Pads():\n"
        "        if p.GetNetCode()>0: c[p.GetNetCode()]+=1\n"
        "print(sum(v-1 for v in c.values() if v>1))\n")


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def counted(v):
    return v.get("type") not in ENV and (v.get("severity") in ("error", "exclusion") or v.get("excluded"))


def filters():
    """The place-v1 build's dropping filter per board, same order as scripts/place_v1_build.py."""
    cands = {c["board"]: c for c in json.load(open(R / "runs/builder/place_cands.json"))["candidates"]}
    p0 = {r["board"]: r for r in jl(PL / "p0_vs_drc.jsonl")}
    t0 = {r["board"]: r for r in jl(PL / "t0_canon.jsonl")}
    p0c = {r["board"]: r for r in jl(PL / "p0.jsonl")}
    for r in jl(PL / "reserve_route.jsonl"):
        t0[r["board"]] = {"T0": r["T0"], "T1": r["T1"], "T2": r["T2"]}
    out = {}
    for b, c in cands.items():
        if b not in p0c or b not in p0:
            out[b] = "not recorded"
        elif not p0c[b]["pass"]:
            out[b] = "place_p0 fail"
        elif p0[b]["kicad_free_overlaps"] != 0:
            out[b] = "kicad free-part overlap"
        elif b not in t0:
            out[b] = "not routed"
        elif not t0[b]["T0"]:
            out[b] = "T0 false"
        elif t0[b]["T1"] != 0:
            out[b] = "T1 nonzero"
        else:
            nf = c["fp"] - len(json.load(open(PL / b / "fixed.json"))["fixed"])
            out[b] = ("free parts under 3" if nf < MIN_FREE else "T2 below 1") if t0[b]["T2"] != 1.0 or nf < MIN_FREE \
                else "same-repo duplicate"
    return out


def one(x):
    b = x["board"]
    d = O / b
    d.mkdir(parents=True, exist_ok=True)
    rj = d / "row.json"
    if rj.exists():
        return json.load(open(rj))
    row = {"board": b, "ref_p0": x["ref_p0"], "free_parts": None, "placer": None, "p0": None,
           "p0_reason": None, "drc_items": None, "drc_by_type": None, "class": "NOT PLACED"}
    try:
        fx = json.load(open(PL / b / "fixed.json"))
        row["free_parts"] = len(fx["free"])
        if not row["free_parts"]:
            row["placer"] = "no free parts"
        else:
            p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.place.placer",
                                str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"), str(d / "placed.kicad_pcb"),
                                "--budget-s", "300", "--channel", "1", "--spread", "2"],
                               capture_output=True, text=True, timeout=420, cwd=R)
            ln = [y for y in p.stdout.splitlines() if y.startswith("{")]
            s = json.loads(ln[-1]) if ln else {}
            if s.get("ok") and (d / "placed.kicad_pcb").exists():
                row["placer"] = "placed"
            else:
                err = str(s.get("error") or p.stderr[-160:] or "exit %s" % p.returncode)
                row["placer"] = "no room" if p.returncode == 3 else "error: " + err.replace("\n", " ")[:120]
        if row["placer"] == "placed":
            q = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.placement",
                                str(PL / b / "input.kicad_pcb"), str(d / "placed.kicad_pcb"), str(PL / b / "fixed.json")],
                               capture_output=True, text=True, cwd=R, timeout=600)
            ln = [y for y in q.stdout.splitlines() if y.startswith("{")]
            r = json.loads(ln[-1]) if ln else {"P0_ok": False, "reasons": ["noout: " + q.stderr[-100:]]}
            row["p0"] = bool(r.get("P0_ok"))
            rs = r.get("reasons") or []
            row["p0_reason"] = rs[0][:100] if rs else None
            if "outline" in (row["p0_reason"] or "") and "close" in (row["p0_reason"] or ""):
                row["placer"] = "outline not closed"
            subprocess.run(["taskset", "-c", CPUS, str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json",
                            "--severity-all", "-o", str(d / "drc.json"), str(d / "placed.kicad_pcb")],
                           capture_output=True, timeout=300)
            v = json.load(open(d / "drc.json")).get("violations", [])
            c = Counter(y["type"] for y in v if counted(y))
            row["drc_items"], row["drc_by_type"] = sum(c.values()), dict(c)
            if row["p0"]:
                row["class"] = "CAN BE CLEAN" if row["drc_items"] == 0 else "INPUT ITEMS"
    except Exception as e:  # noqa: BLE001
        row["placer"] = row["placer"] or "error: " + str(e)[:120]
    json.dump(row, open(rj, "w"))
    return row


def conns(b):
    from router.place.make_input import KICAD_PYTHON
    p = subprocess.run([KICAD_PYTHON, "-c", CONN, str(PL / b / "input.kicad_pcb")], capture_output=True, text=True,
                       timeout=120)
    try:
        return int(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return None


def main():
    O.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    bs = jl(POOL)
    if cmd == "readme":
        (O / "README.md").write_text("# pool-v2 (pcb-mw8k): the %d boards\n\nBoards of pcb-yf8 "
                                     "(runs/builder/placement-v3-pool/boards.jsonl): %s\n"
                                     % (len(bs), ", ".join(x["board"] for x in bs)))
        print(len(bs))
    elif cmd == "run":
        sel = sys.argv[2:]
        with ThreadPoolExecutor(4) as ex:
            rows = list(ex.map(one, [x for x in bs if not sel or x["board"] in sel]))
        print(json.dumps(Counter(r["class"] for r in rows)))
    elif cmd == "table":
        flt = filters()
        rows = [json.load(open(O / x["board"] / "row.json")) for x in bs]
        with ThreadPoolExecutor(4) as ex:
            cn = list(ex.map(lambda r: conns(r["board"]), rows))
        hdr = ["board", "ref_p0", "place_v1_filter", "free_parts", "connections", "placer", "p0", "drc_items_by_type",
               "class"]
        with open(O / "table.tsv", "w") as f:
            f.write("\t".join(hdr) + "\n")
            for r, c in zip(rows, cn):
                r["connections"] = c
                r["filter"] = flt.get(r["board"], "not recorded")
                f.write("\t".join(str(v) for v in [
                    r["board"], "yes" if r["ref_p0"] else "no", r["filter"], r["free_parts"], c, r["placer"],
                    "" if r["p0"] is None else ("pass" if r["p0"] else "fail: %s" % r["p0_reason"]),
                    json.dumps(r["drc_by_type"]) if r["drc_by_type"] is not None else "", r["class"]]) + "\n")
        cl = Counter(r["class"] for r in rows)
        can = [r for r in rows if r["class"] == "CAN BE CLEAN"]
        big = sorted(can, key=lambda r: -(r["connections"] or 0))[:5]
        s = {"n": len(rows), "classes": dict(cl), "can_by_filter": dict(Counter(r["filter"] for r in can)),
             "can_ref_p0": sum(1 for r in can if r["ref_p0"]),
             "top5": [(r["board"], r["connections"]) for r in big],
             "placer": dict(Counter(r["placer"] for r in rows))}
        json.dump(s, open(O / "summary.json", "w"), indent=1)
        print(json.dumps(s)[:900])


if __name__ == "__main__":
    main()
