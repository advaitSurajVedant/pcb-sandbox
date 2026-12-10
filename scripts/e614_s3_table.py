"""E614 step 3 final: 2x2 table, stop points, P8000 mask count -> runs/e614/step3.json (informational)."""
import collections
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.append("/usr/lib/python3/dist-packages")
import pcbnew  # noqa: E402
import e611_legs as E  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402

OUT = ROOT / "runs/e614"
widths = {(o["board"], o["net"]): o for o in json.load(open(OUT / "step3_widths.json"))}
res, per = [], {}
for sub in ("P8000", "srambo", "tiny-8088"):
    for line in (OUT / f"own_{sub}.jsonl").open():
        o = json.loads(line)
        w = widths[(sub, o["net"])]
        viol = o.get("fr_unrouted_violations")
        rej = bool(o.get("error")) or not o.get("found") or bool(o.get("new_drc")) or (viol and (viol[1] != "0"))
        # own wires judged by FR: unrouted of the whole run is the other nets' pins, so use open_after + DRC
        o["own"] = "OWN-REJECTED" if rej else "OWN-OK"
        o["board"] = sub
        o["mismatch"] = w["mismatch"]
        o["bad"] = bool(w["mismatch"] or rej)
        res.append(o)
tab = collections.Counter((("found" if o["step1_found"] else "notlaid"), ("bad" if o["bad"] else "neither")) for o in res)
cnt = collections.Counter((("found" if o["step1_found"] else "notlaid"), o["own"], o["mismatch"]) for o in res)
nl = [o for o in res if not o["step1_found"]]
fd = [o for o in res if o["step1_found"]]
nl_bad = sum(o["bad"] for o in nl)
fd_bad = sum(o["bad"] for o in fd)
nl_ok_nomis = sum((o["own"] == "OWN-OK" and not o["mismatch"]) for o in nl)
word = ("HARNESS-STRICTER" if nl_bad >= 17 and (fd_bad / max(1, len(fd))) <= 0.5 * (nl_bad / max(1, len(nl)))
        else "SEARCH-FAILS" if nl_ok_nomis >= 26 else "MIXED")

# step 4: stop point of the not-laid nets in the step-1 output board
stops = {}
for o in res:
    sub, net = o["board"], o["net"]
    d = OUT / "work" / (sub + "_" + re.sub(r"\W", "_", net)) / "out.kicad_pcb"
    if not d.exists():
        stops[(sub, net)] = "nofile"
        continue
    b = pcbnew.LoadBoard(str(d))
    segs = [t for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() != "PCB_VIA"]
    pads = [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in b.GetPads() if p.GetNetname() == net]
    if not segs:
        stops[(sub, net)] = "no-wire"
        continue
    ends = collections.Counter()
    for t in segs:
        for p in (t.GetStart(), t.GetEnd()):
            ends[(round(p.x / 1e3), round(p.y / 1e3))] += 1
    vias = {(round(v.GetPosition().x / 1e3), round(v.GetPosition().y / 1e3)) for v in b.GetTracks()
            if v.GetClass() == "PCB_VIA" and v.GetNetname() == net}
    dang = [(k[0] / 1e3, k[1] / 1e3) for k, n in ends.items() if n == 1 and k not in vias]
    dang = [p for p in dang if min([math.dist(p, q) for q in pads] or [9]) > 0.05]
    if not dang:
        stops[(sub, net)] = "wire-reaches-pads-open-elsewhere"
    else:
        near = [min(math.dist(p, q) for q in pads) <= 1.0 for p in dang]
        stops[(sub, net)] = "pad-entry" if all(near) else "mid-route"
for o in res:
    o["stop"] = stops[(o["board"], o["net"])]
stopc = collections.Counter((("found" if o["step1_found"] else "notlaid"), o["stop"]) for o in res)

# step 6: P8000 solder_mask_bridge PTH+Track on the stored board, same nets
for name, r, i, d in E.boards():
    if "P8000" in name:
        dd = F.drc(r)
        nets = {o["net"] for o in res if o["board"] == "P8000"}
        tot = on = 0
        for v in dd.get("violations") or []:
            if v["type"] != "solder_mask_bridge":
                continue
            ds = [(it.get("description") or "") for it in v.get("items") or []]
            if sorted(x.split(" ")[0] for x in ds) != ["PTH", "Track"]:
                continue
            tot += 1
            tr = next(x for x in ds if x.startswith("Track"))
            m = re.search(r"\[([^\]]*)\]", tr)
            on += bool(m and m.group(1) in nets)
        mask = {"stored_total_PTH_Track": tot, "stored_on_the_20_nets": on, "all_violations": len(dd.get("violations") or [])}
        break
out = {"word": word, "table_2x2_found_notlaid_by_bad": {f"{k[0]}|{k[1]}": v for k, v in tab.items()},
       "own_by_group": {f"{k[0]}|{k[1]}|mismatch={k[2]}": v for k, v in cnt.items()},
       "not_laid": len(nl), "found": len(fd), "nl_bad": nl_bad, "fd_bad": fd_bad, "nl_ok_nomismatch": nl_ok_nomis,
       "stops": {f"{k[0]}|{k[1]}": v for k, v in stopc.items()}, "p8000_mask": mask,
       "per_board_own": {s: dict(collections.Counter((("found" if o["step1_found"] else "notlaid") + "|" + o["own"]) for o in res if o["board"] == s)) for s in ("P8000", "srambo", "tiny-8088")}}
(OUT / "step3.json").write_text(json.dumps(out, indent=1))
(OUT / "step3_rows.json").write_text(json.dumps([{k: o.get(k) for k in ("board", "net", "step1_found", "kind", "own", "mismatch", "stop", "found", "new_drc", "fr_unrouted_violations", "error")} for o in res], indent=0))
print(json.dumps(out)[:1800])
