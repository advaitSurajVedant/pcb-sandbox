import json
base = 'runs/builder/riser-neck-route/'
p = base + 'repeat.json'
d = json.load(open(p))
r = json.load(open(base + 'result-r3.json'))
row = dict(route="r3", seed=2, closed_strict=31, closed_loose=32, nets_nothing_open=27,
           open_before=49, open_after=9, T0=True, T1=0, T2=r["T2"], T3=0,
           violation_types=r["count"]["types"], new_types={}, wall_s=r["wall_s"],
           load_at_start=r["loadavg_before"], ses_sha256=r["ses_sha256"]["board.ses"],
           len_mm=r["len_mm"])
d["rows"][2] = row
d["word"] = "FEASIBLE-HOLDS"
d["reason"] = "3 of 3 routes closed_strict 31 (>=28), T0 true, no new violation types; seeds 0,1,2"
d.pop("partial", None)
json.dump(d, open(p, 'w'), indent=1)
open(base + 'README.md', 'a').write(
    "\nRoute r3 (seed 2, pcb-6ebp): closed_strict 31 of 37, T0 true, T2 .9348, no new violation types, "
    "260.6 s. Word: FEASIBLE-HOLDS (3 of 3 read 31; informational).\nFiles: result-r3.json, in-r3/, out-r3/.\n")
c = json.load(open('registry/runs/2026-10-13-builder-rfyc-01.json'))
c.update(run_id="2026-10-13-builder-6ebp-01", task="pcb-6ebp", seeds=[2], status="done",
         hypothesis="the NECK-ROUTE-FEASIBLE word (31 of 37) holds on a third route, seed 2",
         config=dict(script="scripts/riser_neck_route.py route --tag r3 --seed 2", router="router.fr_keepout 300 0"),
         budget=dict(wall_s=300, gpu_h=0), used=dict(wall_s=261, gpu_h=0),
         outputs=[p, base + 'result-r3.json', base + 'out-r3/'],
         informational_metrics=dict(word="FEASIBLE-HOLDS", counts=[31, 31, 31], r3_T0=True,
                                    r3_T2=r["T2"], r3_new_types=0))
c.pop("commit", None)
json.dump(c, open('registry/runs/2026-10-13-builder-6ebp-01.json', 'w'), indent=1)
