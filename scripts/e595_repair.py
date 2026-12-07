"""E595 step 1: placer copper-contact repair alone on the record's returned layouts (no routing).
usage: nice -n 19 uv run python scripts/e595_repair.py [board ...]   -> runs/e595-repair/{out,rows.json,table.md}
Loads each stored placed.kicad_pcb (record run r1; r2/r3 md5-checked), sets the placer's positions from it, runs
Placer.repair() (the v6 pass --copper-contact runs after refine; channel 0 margins, grid as the placer picks), writes
only moved parts. Unmoved parts keep their exact stored pose. Then contacts (e594_preroute count) and P0 before/after."""
import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.place import pcb_ops  # noqa: E402
from router.place.placer import Placer, Problem  # noqa: E402
from eval import placement  # noqa: E402

REC = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r%d/place-v2-rs2"
OUT = ROOT / "runs/e595-repair"
CONTACT = {"shorting_items", "clearance", "hole_clearance", "copper_edge_clearance", "solder_mask_bridge"}


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def drc_counts(pcb, work):
    out = Path(work) / "drc.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all",
                    "--output", str(out), str(pcb)], capture_output=True, text=True)
    rep = json.load(open(out))
    contacts = [v for v in rep["violations"] if v["type"] in CONTACT]
    zero = [v for v in contacts if v["type"] == "shorting_items" or "actual 0 mm" in v["description"]
            or "actual 0.00" in v["description"]]
    return {"drc_all": len(rep["violations"]), "contacts": len(contacts), "zero_gap": len(zero),
            "shorts": sum(1 for v in contacts if v["type"] == "shorting_items")}


def p0(inp, placed, fixed, work):
    r = placement.check(inp, placed, fixed, workdir=work)
    return bool(r["P0_ok"]), [str(x)[:120] for x in r["reasons"][:3]]


def repair_one(board):
    src = ROOT / (REC % 1) / board
    S = src / "place"
    work = OUT / "out" / board
    work.mkdir(parents=True, exist_ok=True)
    placed = src / "placed.kicad_pcb"
    row = {"board": board, "same_r2_r3": md5(placed) == md5(ROOT / (REC % 2) / board / "placed.kicad_pcb") ==
           md5(ROOT / (REC % 3) / board / "placed.kicad_pcb")}
    wb = work / "before"
    wb.mkdir(exist_ok=True)
    row["before"] = drc_counts(placed, wb)
    row["p0_before"] = p0(S / "input.kicad_pcb", placed, S / "fixed.json", wb)[0]
    dump = pcb_ops.dump(placed, S / "fixed.json", netless=True)
    prob = Problem(dump, 0.0, 0.0, 0.0, 1.0, 1e-3, 0.0, None, 1.0, 0.0)
    xs, ys = prob.bbox[2] - prob.bbox[0], prob.bbox[3] - prob.bbox[1]
    g0 = 0.25 if max(xs, ys) <= 250 else 0.5
    pl = Placer(prob, g0, time.time() + 600)
    pose = {}
    for k, p in enumerate(prob.free):
        r = int(round((p["rot0"] % 360) / 90.0)) % 4
        r = r if r < len(p["var"]) else 0
        bx = p["var"][r]["box"]
        cx, cy = p["x"] + bx[0] - prob.mg[k], p["y"] + bx[1] - prob.mg[k]
        i, j = int(round((cx - pl.ox) / g0)), int(round((cy - pl.oy) / g0))
        pl.pos[k] = (r, i, j)
        pl._add(k, pl.pos[k], 1)
        pose[p["uuid"]] = (p["x"], p["y"], p["rot0"])
    before = list(pl.pos)
    n0, n1 = pl.repair() if pl.nl_on else (0, 0)
    plan = dict(pose)
    moved = []
    newp = pl.plan()
    for k, p in enumerate(prob.free):
        if pl.pos[k] != before[k]:
            plan[p["uuid"]] = newp[p["uuid"]]
            moved.append(p["ref"])
    row.update(contact_parts_before=n0, contact_parts_after=n1, moved=moved, grid=g0)
    outpcb = work / "placed.kicad_pcb"
    if moved:
        pcb_ops.write(placed, outpcb, plan)
        pro = placed.with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copyfile(pro, outpcb.with_suffix(".kicad_pro"))
    else:
        shutil.copyfile(placed, outpcb)
        pro = placed.with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copyfile(pro, outpcb.with_suffix(".kicad_pro"))
    dru = placed.with_suffix(".kicad_dru")
    if dru.exists():
        shutil.copyfile(dru, outpcb.with_suffix(".kicad_dru"))
    row["changed"] = bool(moved)
    if moved:
        wa = work / "after"
        wa.mkdir(exist_ok=True)
        row["after"] = drc_counts(outpcb, wa)
        ok, why = p0(S / "input.kicad_pcb", outpcb, S / "fixed.json", wa)
        row["p0_after"], row["p0_why"] = ok, why
    else:
        row["after"], row["p0_after"] = row["before"], row["p0_before"]
    return row


def main():
    boards = sys.argv[1:] or sorted(d.name for d in (ROOT / (REC % 1)).iterdir() if (d / "placed.kicad_pcb").is_file())
    rows_f = OUT / "rows.json"
    OUT.mkdir(parents=True, exist_ok=True)
    rows = {r["board"]: r for r in json.load(open(rows_f))["rows"]} if rows_f.is_file() and sys.argv[1:] else {}
    t0 = time.strftime("%H:%M:%S")
    for b in boards:
        try:
            rows[b] = repair_one(b)
        except Exception as e:  # noqa: BLE001
            rows[b] = {"board": b, "error": repr(e)[:200]}
        print(b[:30], rows[b].get("changed"), rows[b].get("moved"), flush=True)
        json.dump({"start": t0, "end": time.strftime("%H:%M:%S"), "rows": list(rows.values())}, open(rows_f, "w"), indent=1)


main()
