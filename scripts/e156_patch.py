import re
p='router/fr_keepout/legalize.py'
s=open(p).read()
s=s.replace('''import math
import re
''','''import math
import os
import re
''',1)
s=s.replace('''def offenders(report: dict, routed: set[str]) -> set[str]:
    """Routed item uuids named by a conflict violation (excluded ones skipped)."""
    out = set()
    for v in report.get("violations") or []:
        if v.get("type") not in CONFLICT_TYPES or drc._is_excluded(v):
            continue
        for it in v.get("items") or []:
            if it.get("uuid") in routed:
                out.add(it["uuid"])
''','''def _segments_only() -> bool:
    """E156 switch: a clearance violation removes only the later-laid routed item it names."""
    return os.environ.get("PCB_LEGALIZE_SEGMENTS") == "1"


def offenders(report: dict, routed: set[str], order: dict[str, int] | None = None) -> set[str]:
    """Routed item uuids named by a conflict violation (excluded ones skipped).

    With PCB_LEGALIZE_SEGMENTS=1 and `order` (uuid -> position in the board file), a clearance-type violation
    naming several routed items removes only the last-laid one; shorts and dangling stay as before."""
    out = set()
    seg = _segments_only() and order is not None
    for v in report.get("violations") or []:
        if v.get("type") not in CONFLICT_TYPES or drc._is_excluded(v):
            continue
        hit = [it["uuid"] for it in v.get("items") or [] if it.get("uuid") in routed]
        if seg and len(hit) > 1 and v.get("type") in ("clearance", "tracks_crossing", "hole_clearance"):
            hit = [max(hit, key=lambda u: order.get(u, -1))]
        out.update(hit)
''',1)
s=s.replace('''        bad = offenders(r["report"], routed)
''','''        order = {u: i for i, c in enumerate(tree) if (u := geom.uuid_of(c))}
        bad = offenders(r["report"], routed, order)
''',1)
open(p,'w').write(s)
