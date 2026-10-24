"""Make runs/builder/e074/dry.json from dry3.json (plus the two facts measured by hand), print one summary line."""
import json

d = json.load(open("runs/builder/e074/dry3.json"))
rows = []
for r in d["rows"]:
    t = r.get("types") or {}
    rows.append(dict(board=r["board"], bundles_planned=r["bundles"], bundles_laid=r["bundles_laid"],
                     skipped_overfull=r["skipped_overfull"], no_fit_in_corridor=r["no_fit"], wires_laid=r["laid"],
                     conns_closed_by_laid_copper=r["core"], shorts=r["shorts"], clearance=r["clearance"],
                     other_errors_same_as_input=r["errors"], seconds=r["seconds"], plan_s=r["plan_s"],
                     plan_overfull=r["plan_overfull"]))
out = dict(rows=rows, notes=[
    "core-only, no Freerouting; DRC on core copper; Horticulture's 228 errors are the input board's own (199 annular_width, "
    "24 solder_mask_bridge in the unrouted input too)",
    "without the switch the core makes 2 connections on the 120-channel board (74 s), with it 0 (79 s)",
    "why 0 on LED_port-status/120-channel: the core draws a bundle only if its corridor has >= 4 cell sides "
    "(lanes.draw_lanes trim=1 each end); shorter bundles ('short' 58 / 2) and failed pad stubs (36 dropped) go to Freerouting; "
    "whole-bundle rule then drops 28 more on the 120-channel board"])
json.dump(out, open("runs/builder/e074/dry.json", "w"), indent=1)
print(json.dumps(dict(boards=len(rows), laid=[r["wires_laid"] for r in rows], closed=[r["conns_closed_by_laid_copper"] for r in rows],
                      shorts=sum(r["shorts"] for r in rows), clearance=sum(r["clearance"] for r in rows))))
