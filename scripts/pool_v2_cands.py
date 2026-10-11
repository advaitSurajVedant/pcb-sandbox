"""pcb-msfx: candidate table for a second placement suite (informational; no routing, no placer run).
usage: taskset -c 8-15,24-31 uv run python scripts/pool_v2_cands.py [table|files]
 table: runs/builder/pool-v2-cands/table.tsv (104 rows; resumable: per board cache in <board>/cache.json)
 files: data/manifests/place-v2-candidates.json, runs/builder/pool-v2-cands/{summary.json}
Split of counted DRC items (pool_v2.counted) of a placed board: INTRINSIC = every footprint involved is fixed,
or exactly one footprint and no board item, or no footprint; PLACEMENT = everything else."""
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "scripts"))
PL = R / "runs/builder/pl"
POOL = R / "runs/builder/pool-v2"
GRIDT = R / "runs/builder/pool-v2-grid/table.tsv"
OUT = R / "runs/builder/pool-v2-cands"
KPY = "/usr/bin/python3"
UUIDMAP = R / "scripts/_uuidmap.py"
REF = re.compile(r"(?:\bof |^Footprint )(\S+)")
MIN_FREE = 3


def classify(items, fixed_refs=None, fixed_uuids=None, fp_of=None):
    """items: list of {"uuid","description"}; fp_of: uuid -> footprint uuid (None = board item) or missing.
    Returns (kind, unmapped uuids). Unmapped uuids fall back to the part name in the description."""
    fps, board, unm = set(), 0, []
    for it in items:
        u = it.get("uuid")
        if fp_of is not None and u in fp_of:
            if fp_of[u] is None:
                board += 1
            else:
                fps.add(("u", fp_of[u]))
            continue
        unm.append(u)
        m = REF.search(it.get("description", ""))
        if m:
            fps.add(("r", m.group(1)))
        else:
            board += 1
    free = [k for k in fps if (k[1] not in (fixed_uuids or ())) if k[0] == "u"] + \
           [k for k in fps if k[0] == "r" and k[1] not in (fixed_refs or ())]
    if not fps or not free:
        kind = "intrinsic"
    elif len(fps) == 1 and not board:
        kind = "intrinsic"
    else:
        kind = "placement"
    return kind, unm


def split(violations, fp_of, fixed_uuids, fixed_refs):
    """violations: counted violations of a drc.json. Returns dict of counts."""
    ni = npl = 0
    ptypes, unmapped, n_items = Counter(), [], 0
    for v in violations:
        its = v.get("items", [])
        n_items += len(its)
        kind, unm = classify(its, fixed_refs, fixed_uuids, fp_of)
        unmapped += unm
        if kind == "intrinsic":
            ni += 1
        else:
            npl += 1
            ptypes[v["type"]] += 1
    return {"intrinsic_items": ni, "placement_items": npl, "placement_types": dict(ptypes),
            "unmapped": len(set(unmapped)), "item_uuids": n_items}


def rules(row):
    """rule_A, rule_B of one row (dict: class, outline_closed, free_parts, has_split, intrinsic_items, legal_known)."""
    a = row["class"] == "CAN BE CLEAN"
    b = bool(row["outline_closed"] and (row["free_parts"] or 0) >= MIN_FREE and row["has_split"]
             and row["intrinsic_items"] == 0 and row["legal_known"])
    return a, b


def kept(rows, key):
    """repository rule: the rule's yes, repo not in place-v1, most footprints among the rule's boards of the repo."""
    best = {}
    for r in sorted(rows, key=lambda r: r["board"]):
        if r[key] and not r["repo_in_place_v1"]:
            c = best.get(r["repository"])
            if c is None or r["footprints"] > c["footprints"]:
                best[r["repository"]] = r
    ids = {r["board"] for r in best.values()}
    return [r["board"] in ids for r in rows]


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def uuidmap(pcb):
    p = subprocess.run([KPY, str(UUIDMAP), str(pcb)], capture_output=True, text=True, timeout=300)
    return json.loads(p.stdout.strip().splitlines()[-1])


def board_split(b, placed, drc, fixed_json):
    fx = json.load(open(fixed_json))["fixed"]
    from pool_v2 import counted
    viol = [v for v in json.load(open(drc)).get("violations", []) if counted(v)]
    return split(viol, uuidmap(placed), {f["uuid"] for f in fx}, {f["ref"] for f in fx})


def grid_for(b):
    """grid_place for a no-room board: status, P0, DRC-based split. Cached."""
    d = OUT / b
    d.mkdir(parents=True, exist_ok=True)
    cj = d / "cache.json"
    if cj.exists():
        return json.load(open(cj))
    from eval.place_suite import grid_place
    from pool_v2 import counted  # noqa: F401
    res = {"grid_status": None, "grid_p0": None, "split": None}
    r = grid_place(PL / b, d)
    res["grid_status"] = "ok" if r["status"] == "ok" else r["status"]
    if r["status"] == "ok":
        placed = Path(r["placed"])
        q = subprocess.run([sys.executable, "-m", "eval.placement", str(PL / b / "input.kicad_pcb"), str(placed),
                            str(PL / b / "fixed.json")], capture_output=True, text=True, cwd=R, timeout=600)
        ln = [y for y in q.stdout.splitlines() if y.startswith("{")]
        j = json.loads(ln[-1]) if ln else {"P0_ok": False}
        res["grid_p0"] = bool(j.get("P0_ok"))
        drc = d / "drc.json"
        subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "-o",
                        str(drc), str(placed)], capture_output=True, timeout=300)
        res["split"] = board_split(b, placed, drc, PL / b / "fixed.json")
    json.dump(res, open(cj, "w"))
    return res


def dev_maps():
    dev, dev_authors, mj = {}, {}, {}
    for m in ("dev-v2", "dev-v1"):
        f = R / "data/manifests" / f"{m}.json"
        if f.exists():
            for i in json.load(open(f))["ids"]:
                dev.setdefault(i.split("__", 1)[-1], []).append(m)
    for x in jl(R / "data/manifest.jsonl"):
        mj[x["id"].split("__", 1)[-1]] = x
    for b, ms in dev.items():
        if b in mj:
            dev_authors.setdefault(mj[b].get("author_repo"), set()).update(ms)
    return dev, dev_authors


def build_rows():
    cands = {c["board"]: c for c in json.load(open(R / "runs/builder/place_cands.json"))["candidates"]}
    pv1 = json.load(open(R / "data/manifests/place-v1.json"))
    pv1_repos = {b["repository"] for b in pv1["boards"]}
    dev, dev_authors = dev_maps()
    trows = list(csv.DictReader(open(POOL / "table.tsv"), delimiter="\t"))
    gstat = {r["board"]: r["grid_pack_status"] for r in csv.DictReader(open(GRIDT), delimiter="\t")}
    repo_of = {r["board"]: cands[r["board"]]["author"] for r in trows}
    rows = []
    for t in trows:
        b = t["board"]
        c = cands[b]
        fx = json.load(open(PL / b / "fixed.json"))["fixed"]
        row = {"board": b, "class": t["class"], "ref_p0": t["ref_p0"], "place_v1_filter": t["place_v1_filter"],
               "placer": t["placer"], "free_parts": int(t["free_parts"]) if t["free_parts"] not in ("", "None") else 0,
               "connections": t["connections"], "repository": c["author"],
               "author": c["author"].rstrip("/").split("/")[-2], "footprints": c["fp"], "fixed": len(fx),
               "copper_layers": c["layers"], "in_dev": dev.get(b, []),
               "author_in_dev": sorted(dev_authors.get(c["author"], [])),
               "repo_in_place_v1": c["author"] in pv1_repos,
               "repo_twins": sorted(x for x, rp in repo_of.items() if rp == c["author"] and x != b)}
        row["outline_closed"] = t["placer"] != "outline not closed"
        sp, g, g0 = None, "not run", None
        d = POOL / b
        if (d / "drc.json").exists() and (d / "placed.kicad_pcb").exists():
            sp = board_split(b, d / "placed.kicad_pcb", d / "drc.json", PL / b / "fixed.json")
        if b in gstat:
            g = gstat[b]
        if t["placer"] == "no room":
            r = grid_for(b)
            g, g0 = r["grid_status"], r["grid_p0"]
            if r["split"]:
                sp = r["split"]
        row["grid_pack_status"] = "ok" if g == "ok" else g
        row["split_source"] = "placement-v4" if (d / "drc.json").exists() else ("grid" if sp else "")
        row["has_split"] = sp is not None
        row.update(sp or {"intrinsic_items": None, "placement_items": None, "placement_types": {}, "unmapped": 0,
                          "item_uuids": 0})
        row["legal_known"] = bool(t["ref_p0"] == "yes" or t["p0"] == "pass" or g0)
        # the rule reads intrinsic_items = 0; a missing split is not 0
        tmp = dict(row)
        tmp["intrinsic_items"] = row["intrinsic_items"] if row["has_split"] else -1
        row["rule_A"], row["rule_B"] = rules(tmp)
        rows.append(row)
    ka, kb = kept(rows, "rule_A"), kept(rows, "rule_B")
    for r, x, y in zip(rows, ka, kb):
        r["kept_A"], r["kept_B"] = x, y
    return rows


COLS = ["board", "class", "ref_p0", "place_v1_filter", "placer", "free_parts", "connections", "repository",
        "author", "footprints", "fixed", "copper_layers", "in_dev", "author_in_dev", "repo_in_place_v1",
        "repo_twins", "outline_closed", "grid_pack_status", "split_source", "intrinsic_items", "placement_items",
        "placement_types", "unmapped", "legal_known", "rule_A", "rule_B", "kept_A", "kept_B"]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "table"
    OUT.mkdir(parents=True, exist_ok=True)
    import os
    try:  # pin like taskset -c 8-15,24-31 (children inherit)
        os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
    except OSError:
        pass
    rows = build_rows()
    with open(OUT / "table.tsv", "w") as f:
        f.write("\t".join(COLS) + "\n")
        for r in rows:
            f.write("\t".join(json.dumps(r[c]) if isinstance(r[c], (list, dict)) else
                              ("yes" if r[c] is True else "no" if r[c] is False else "" if r[c] is None else str(r[c]))
                              for c in COLS) + "\n")
    json.dump(rows, open(OUT / "rows.json", "w"))
    tot_items = sum(r["item_uuids"] for r in rows)
    tot_unm = sum(r["unmapped"] for r in rows)
    print(json.dumps({"rows": len(rows), "rule_A": sum(r["rule_A"] for r in rows),
                      "rule_B": sum(r["rule_B"] for r in rows), "kept_A": sum(r["kept_A"] for r in rows),
                      "kept_B": sum(r["kept_B"] for r in rows), "unmapped": tot_unm, "item_uuids": tot_items}))


if __name__ == "__main__":
    main()
