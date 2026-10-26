"""E138 arm B: remove the plan's tracks and vias that sit in a copper DRC error (KiCad's python: pcbnew). Usage: e138_strip <plan.kicad_pcb>
Edits the file in place; prints one JSON line {removed, flagged, by_type}."""
import collections
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP = {"solder_mask_bridge", "lib_footprint_issues", "text_height", "silk_over_copper", "silk_edge_clearance", "silk_overlap",
        "courtyards_overlap", "text_thickness", "unconnected_items", "footprint_type_mismatch", "extra_footprint", "missing_footprint"}


def main(plan):
    import pcbnew
    root = Path(__file__).resolve().parents[2]
    rep = Path(tempfile.mkdtemp()) / "drc.json"
    subprocess.run([str(root / "tools/kicad-cli"), "pcb", "drc", "--severity-all", "--format", "json", "-o", str(rep), plan],
                   capture_output=True, text=True)
    viol = json.loads(rep.read_text()).get("violations", [])
    bad, types = set(), collections.Counter()
    for v in viol:
        if v["type"] in SKIP:
            continue
        for it in v.get("items", []):
            if it.get("description", "").startswith(("Track", "Via")):
                bad.add(it["uuid"])
                types[v["type"]] += 1
    b = pcbnew.LoadBoard(plan)
    n = 0
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() in bad:
            b.Remove(t)
            n += 1
    if n:
        pcbnew.SaveBoard(plan, b)
    print(json.dumps({"removed": n, "flagged": len(bad), "by_type": dict(types)}))


if __name__ == "__main__":
    main(sys.argv[1])
