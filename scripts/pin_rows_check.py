"""pcb-3i4h step 1: pin groups, rows (designer vs joint-search-v5), opens on pin-group nets.
Writes runs/builder/pin-rows-v1/step1.json; prints <= 20 lines. Stored data only."""
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pcbnew

from router.place import pin_rows as pr

RUNS = ["runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r%d/place-v2-rs" % i for i in (1, 2, 3)]
OUT = Path("runs/builder/pin-rows-v1")


def load(path):
    b = pcbnew.LoadBoard(str(path))
    out = {}
    for fp in b.GetFootprints():
        pads = []
        for p in fp.Pads():
            pos = p.GetPosition()
            pads.append((p.GetNumber(), p.GetNetname(), pos.x / 1e6, pos.y / 1e6))
        bb = fp.GetBoundingBox(False)
        c = fp.GetPosition()
        out[fp.GetReference()] = {"pads": pads, "x": c.x / 1e6, "y": c.y / 1e6,
                                  "rot": fp.GetOrientationDegrees(),
                                  "size": max(bb.GetWidth(), bb.GetHeight()) / 1e6}
    return out


def open_nets(drc_path):
    d = json.load(open(drc_path))
    nets = []
    for u in d.get("unconnected_items") or []:
        n = None
        for it in u.get("items", []):
            m = re.search(r"\[(.+)\]", it.get("description") or "")
            if m:
                n = m.group(1)
                break
        nets.append(n)
    return nets


def main():
    rows = [{json.loads(l)["board"]: json.loads(l) for l in open(r + "/rows.jsonl")} for r in RUNS]
    boards = sorted(rows[0])
    res = {}
    for b in boards:
        des = load("runs/fixtures/%s/raw.kicad_pcb" % b)
        groups = pr.find_groups(des)
        rec = {"groups": len(groups), "clean_runs": sum(bool(rw[b]["tiers"].get("clean_pass")) for rw in rows)}
        if groups:
            rec["designer_row"] = sum(pr.in_row(g, des) for g in groups)
            dl = [pr.mean_pin_length(g, des) for g in groups]
            rec["designer_len"] = statistics.mean(x for x in dl if x is not None)
            rj, ll = [], []
            for r in RUNS:
                pb = load("%s/%s/placed.kicad_pcb" % (r, b))
                ok = [g for g in groups if all(x in pb for x in g["parts"] + [g["chip"]])]
                rj.append(sum(pr.in_row(g, pb) for g in ok))
                ll.append(statistics.mean(x for x in (pr.mean_pin_length(g, pb) for g in ok) if x is not None))
            rec["js5_row_by_run"] = rj
            rec["js5_len"] = statistics.mean(ll)
            gn = {n for g in groups for n in g["nets"]}
            rec["group_nets"] = sorted(gn)
        else:
            gn = set()
        ops = []
        for r in RUNS:
            nets = open_nets("%s/%s/routed_drc.json" % (r, b))
            ops.append({"opens": len(nets), "on_group": sum(1 for n in nets if n in gn)})
        rec["opens_by_run"] = ops
        res[b] = rec
    bad = [b for b in boards if res[b]["clean_runs"] < 3]
    good = [b for b in boards if res[b]["clean_runs"] == 3]
    summ = {"boards": len(boards), "not_clean_every_run": len(bad)}
    tg = [b for b in boards if res[b]["groups"]]
    summ["boards_with_groups"] = len(tg)
    summ["groups_total"] = sum(res[b]["groups"] for b in boards)
    summ["designer_row_share"] = sum(res[b].get("designer_row", 0) for b in boards) / max(1, summ["groups_total"])
    for i in range(3):
        summ["js5_row_share_r%d" % (i + 1)] = sum(res[b].get("js5_row_by_run", [0] * 3)[i] for b in boards) / max(1, summ["groups_total"])
    summ["bad_with_open_on_group_r3"] = [b for b in bad if res[b]["opens_by_run"][2]["on_group"] > 0]
    summ["bad_all_opens_on_group_r3"] = [b for b in bad if res[b]["opens_by_run"][2]["opens"] > 0 and res[b]["opens_by_run"][2]["on_group"] == res[b]["opens_by_run"][2]["opens"]]
    summ["bad_with_open_on_group_any_run"] = [b for b in bad if any(o["on_group"] > 0 for o in res[b]["opens_by_run"])]
    summ["bad_no_opens_r3"] = [b for b in bad if res[b]["opens_by_run"][2]["opens"] == 0]
    summ["clean_by_groups"] = sorted(good, key=lambda b: -res[b]["groups"])[:6]
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"summary": summ, "boards": res}, open(OUT / "step1.json", "w"), indent=1)
    for k, v in summ.items():
        print(k, v if not isinstance(v, list) else (len(v), v[:6]))


if __name__ == "__main__":
    sys.exit(main())
