"""pcb-9cz: what the scorer's P0 check says on place-v1 candidates' human references that fail by overlap
where KiCad reports no free-part courtyard overlap. Foreground, no routing.
usage: python3 scripts/p0_reference_split.py [--list | board ...]   (no boards: the 21 by rule)
rows -> runs/builder/p0-ref-split/rows.jsonl (appended; one line per board, last wins in table)."""
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import placement  # noqa: E402

PL = ROOT / "runs/builder/pl"
OUT = ROOT / "runs/builder/p0-ref-split"


def select():
    p0 = {}
    for ln in (PL / "p0.jsonl").read_text().splitlines():
        r = json.loads(ln)
        p0[r["board"]] = r
    out = []
    for ln in (PL / "p0_vs_drc.jsonl").read_text().splitlines():
        r = json.loads(ln)
        b = r["board"]
        q = p0.get(b)
        if q and not q["pass"] and "overlap" in q["causes"] and r["kicad_free_overlaps"] == 0:
            out.append(b)
    return sorted(out)


def one(b):
    d = OUT / b
    d.mkdir(parents=True, exist_ok=True)
    for f in (PL / b).iterdir():
        if f.is_file():
            shutil.copy2(f, d / f.name)
    fixed = json.loads((d / "fixed.json").read_text())
    fixed_u = {str(f["uuid"]) for f in fixed.get("fixed", [])}
    row = {"board": b}
    last = None
    r = None
    for _ in (1, 2):
        try:
            t = time.time()
            r = placement.check(d / "input.kicad_pcb", d / "reference.kicad_pcb", d / "fixed.json", workdir=str(d))
            row["secs"] = round(time.time() - t, 1)
            last = None
            break
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"[:300]
    if last:
        row.update(exception=last, ok=None)
        return row
    g = r.get("geometry", {})
    o = r.get("overlap", {})
    parts = {p["uuid"]: p for p in g.get("parts", [])}
    row.update(ok=r["P0_ok"], reasons=r["reasons"][:12], n_reasons=len(r["reasons"]),
               parsed_ok=r.get("parsed", {}).get("ok"), area_ok=g.get("area_ok"),
               geometry_error=g.get("error"), kicad_courtyards_overlap=o.get("courtyards_overlap"),
               kicad_free_pairs=o.get("free_pairs"), overlap_error=o.get("error"),
               keepout_hits=sum(len(p["keepouts"]) for p in g.get("parts", [])),
               outside=[p["ref"] for p in g.get("parts", []) if (p["outside_mm2"] or 0) > placement.AREA_TOL_MM2],
               no_extent=r.get("no_extent"))

    # the scorer's parts list holds free parts only; a fixed part's courtyard comes from the file (source "file")
    crt = {}
    for fp in placement.footprints(placement.sexpr.parse_file(d / "reference.kicad_pcb")):
        lay = set()
        stack = [fp]
        while stack:
            n = stack.pop()
            for c in n:
                if isinstance(c, list):
                    stack.append(c)
                elif str(c) in ("F.CrtYd", "B.CrtYd"):
                    lay.add(str(c))
        crt[placement.fp_uuid(fp)] = lay

    def side(u, ref, other_u):
        p = parts.get(u)
        if p:
            return {"ref": ref, "fixed": u in fixed_u, "courtyard": p["courtyard"], "extent": p["extent"],
                    "side": p["side"], "source": "scorer parts"}
        sd = parts.get(other_u, {}).get("side")  # pairs are same-side
        has = (sd + ".CrtYd") in crt.get(u, set()) if sd else None
        return {"ref": ref, "fixed": u in fixed_u, "courtyard": has,
                "extent": None if has is None else ("courtyard" if has else "pad box"), "side": sd,
                "source": "file"}

    pairs = []
    for q in g.get("box_overlaps", []):
        ua, ub = q["uuids"]
        pairs.append({"a": q["a"], "b": q["b"], "mm2": q["mm2"], "pa": side(ua, q["a"], ub), "pb": side(ub, q["b"], ua)})
    row["pairs"] = pairs
    return row


if __name__ == "__main__":
    import os
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))  # beside the live job on 0-7,16-23
    OUT.mkdir(parents=True, exist_ok=True)
    boards = sys.argv[1:] or select()
    if boards == ["--list"]:
        bs = select()
        print(len(bs))
        print("\n".join(bs))
        sys.exit()
    with open(OUT / "rows.jsonl", "a" if sys.argv[1:] else "w") as f:  # a full run rewrites the file
        for b in boards:
            r = one(b)
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(b, r.get("ok"), len(r.get("pairs", [])), r.get("exception", ""))
