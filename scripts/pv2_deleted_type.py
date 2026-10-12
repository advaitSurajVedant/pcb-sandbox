"""pcb-h5nb part 1 (informational, no routing): for the 9 place-v2 boards where legalize deletes copper (route a of
placement-v4): COND (would --mask-clearance change the DSN: mask floor vs the DSN's smallest untyped clearance) and the
DRC types that drove legalize pass 1, from a rebuild of the pre-legalize board (import-ses of the stored session, one
DRC, the stage's own offenders rule). Writes runs/builder/pv2-deleted-type/types.tsv."""
import csv
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics, sexpr  # noqa: E402
from router.fr_keepout import keepout, legalize  # noqa: E402

B = ROOT / "runs/builder"
OUT = B / "pv2-deleted-type"
SETS = {"pool31": B / "pool-v2-route", "b6": B / "pool-v2-b6/v4"}
BOARDS = [r["board"] for r in csv.DictReader(open(B / "pv2-budget-time/item3.tsv"), delimiter="\t")]


def main():
    setof = {r["board"]: r["set"] for r in csv.DictReader(open(B / "pool-open-stage/table.tsv"), delimiter="\t")}
    rows = []
    for b in BOARDS:
        wd = SETS[setof[b]] / b / "wd"
        fw = wd / "fr-work"
        info = json.loads((wd / "router.log").read_text().split("\n")[0])
        dsn = (fw / "board.dsn").read_text()
        mask = keepout.pad_to_mask_mm(wd / "placed.kicad_pcb")
        c = keepout.smallest_untyped_clearance(dsn)
        floor = keepout.mask_clearance_floor(dsn, mask)
        row = {"board": b, "dsn_clearance_mm": c, "pad_to_mask_mm": mask, "floor_mm": floor,
               "COND": "yes" if floor else "no", "pass1_deleted_logged": info["legalize"]["history"][0]["deleted"]}
        w = OUT / "work" / b
        if w.exists():
            shutil.rmtree(w)
        w.mkdir(parents=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            for stem in ("board", "input"):
                src = fw / (stem + ext)
                if src.exists():
                    shutil.copyfile(src, w / (stem + ext))
        ses = w / "board.ses"
        txt, _ = keepout.clamp_ses((fw / "board.ses").read_text(), info["minima"]["min_track_width"])
        ses.write_text(txt)
        try:
            kicad_py.run("import-ses", w / "board.kicad_pcb", ses, w / "pre.kicad_pcb")
            for ext in (".kicad_pro", ".kicad_dru"):
                if (w / ("input" + ext)).exists():
                    shutil.copyfile(w / ("input" + ext), w / ("pre" + ext))
            r = drc.run(w / "pre.kicad_pcb", rules_from=w / "input.kicad_pcb", severity_overrides=metrics.POLICY,
                        return_report=True)
            base = legalize._uuids(sexpr.parse_file(w / "input.kicad_pcb"))
            routed = legalize._uuids(sexpr.parse_file(w / "pre.kicad_pcb")) - base
            bad = legalize.offenders(r["report"], routed)
            cnt, by_item = Counter(), {}
            for v in r["report"].get("violations") or []:
                if drc._is_excluded(v):
                    continue
                us = {it.get("uuid") for it in v.get("items") or []} & routed
                t = v.get("type")
                if us and (t in legalize.CONFLICT_TYPES or t == "solder_mask_bridge"):
                    cnt[t] += 1
                    for u in us:
                        by_item.setdefault(u, t)
            items = Counter(by_item.values())
            row.update(pass1_errors=r["errors"], offenders_rebuilt=len(bad),
                       viol_by_type=";".join("%s=%d" % kv for kv in sorted(cnt.items())) or "none",
                       items_by_type=";".join("%s=%d" % kv for kv in sorted(items.items())) or "none")
        except Exception as e:  # noqa: BLE001
            row.update(pass1_errors="NOT-BUILT", offenders_rebuilt="NOT-BUILT",
                       viol_by_type="NOT-BUILT %s" % type(e).__name__, items_by_type="NOT-BUILT")
        rows.append(row)
        print(b, row["COND"], row.get("offenders_rebuilt"), row["pass1_deleted_logged"], flush=True)
    cols = ["board", "dsn_clearance_mm", "pad_to_mask_mm", "floor_mm", "COND", "pass1_deleted_logged", "pass1_errors",
            "offenders_rebuilt", "viol_by_type", "items_by_type"]
    with open(OUT / "types.tsv", "w", newline="") as f:
        wr = csv.DictWriter(f, cols, delimiter="\t", restval="")
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    main()
