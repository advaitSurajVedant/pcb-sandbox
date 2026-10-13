"""joint-search-v3 T1 (informational): placement table, no routing. For every board of place-v2/place-v1 and each
of the search's four states, the placer at the search's settings without and with --copper-contact.
usage: python scripts/js3_t1.py [OUTDIR]   -> OUTDIR/t1.tsv, OUTDIR/rows.jsonl, one JSON summary line."""
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402
from router.search import place_search as ps  # noqa: E402

BASE = {"place-v1": R / "runs/eval/placement-v4-place-v1-p1-e7/place-v1",
        "place-v2": R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"}
STATES = [(ps.STATE0[0], ps.STATE0[1], ())] + [(n, sp, ex) for n, sp, ex in ps.SETTINGS]
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else R / "runs/builder/joint-search-v3-reg")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def one(job):
    suite, b, (name, sp, ex) = job
    pl = BASE[suite] / b / "place"
    d = OUT / "t1" / suite / b / name
    d.mkdir(parents=True, exist_ok=True)
    row = {"suite": suite, "board": b, "state": name}
    for tag, extra in (("off", tuple(ex)), ("on", tuple(ex) + ("--copper-contact",))):
        o = d / (tag + ".kicad_pcb")
        lg = d / (tag + ".log")
        ok = ps.place_with(pl / "input.kicad_pcb", pl / "fixed.json", o, sp, lg, 300.0, extra)
        row[tag + "_ok"] = ok
        if not ok:
            continue
        row[tag + "_sha"] = sha(o)
        try:
            s = json.loads(lg.read_text().strip().splitlines()[-1])
            row[tag + "_contact"] = [s.get("contact_parts"), s.get("contact_fallback")]
        except Exception:
            pass
        if tag == "on":
            c = placement.check(pl / "input.kicad_pcb", o, pl / "fixed.json")
            row["on_P0"] = bool(c["P0_ok"])
        o.unlink()          # keep the table small; the sha256 is the record
    row["changed"] = bool(row.get("on_ok") and row.get("off_ok") and row["on_sha"] != row["off_sha"])
    return row


jobs = [(s, b, st) for s in BASE for b in sorted(p.name for p in BASE[s].iterdir() if (p / "place/input.kicad_pcb").exists())
        for st in STATES]
with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, jobs))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
with open(OUT / "t1.tsv", "w") as f:
    f.write("suite\tboard\tstate\toff_sha\ton_sha\tverdict\ton_P0\tcontact_parts,fallback(on)\n")
    for r in rows:
        v = "CHANGED" if r["changed"] else ("SAME" if r.get("on_ok") and r.get("off_ok") else "PLACER-FAILED")
        f.write("\t".join(str(x) for x in (r["suite"], r["board"], r["state"], r.get("off_sha", "")[:12],
                                           r.get("on_sha", "")[:12], v, r.get("on_P0"), r.get("on_contact"))) + "\n")
ch = {}
for r in rows:
    if r["changed"]:
        ch.setdefault(r["suite"], {}).setdefault(r["board"], []).append(r["state"])
summ = {"n_rows": len(rows), "placer_failed": [(r["suite"], r["board"][:20], r["state"]) for r in rows
                                                 if not (r.get("on_ok") and r.get("off_ok"))],
        "P0_fail_on": [(r["suite"], r["board"][:20], r["state"]) for r in rows if r.get("on_ok") and not r.get("on_P0")],
        "changed": ch}
(OUT / "summary_t1.json").write_text(json.dumps(summ, indent=1))
print(json.dumps({"n_rows": summ["n_rows"], "placer_failed": summ["placer_failed"], "P0_fail_on": summ["P0_fail_on"],
                  "changed_boards": {s: len(b) for s, b in ch.items()}}))
