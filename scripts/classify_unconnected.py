"""Classify unconnected pairs of a routed board: zone-zone, pad-zone, pad-pad, other. Prints one JSON line."""
import collections
import json
import re
import sys
from pathlib import Path

from eval import drc, metrics


def kind(desc):
    d = desc or ""
    if d.startswith("Zone"):
        return "zone"
    if "pad" in d[:12].lower():
        return "pad"
    return "other"


def main(routed, inp):
    r = drc.run(routed, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]
    c = collections.Counter()
    nets = collections.Counter()
    for u in r.get("unconnected_items") or []:
        items = u.get("items", [])
        k = "-".join(sorted(kind(i.get("description")) for i in items)) if len(items) == 2 else "other"
        c[k if k in ("zone-zone", "pad-zone", "pad-pad") else "other"] += 1
        m = re.search(r"\[([^\]]*)\]", items[0].get("description") or "") if items else None
        nets[m.group(1) if m else "?"] += 1
    print(json.dumps({"board": str(routed), "total": sum(c.values()), "kinds": c, "nets": nets.most_common(6)}))


main(Path(sys.argv[1]), Path(sys.argv[2]))
