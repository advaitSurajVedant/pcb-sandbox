"""/usr/bin/python3 -m router.bundle_finish <src> <dst> <budget_s> : run finish(), print one JSON line (E066)."""
import json
import sys

from .finish import finish

if __name__ == "__main__":
    res = finish(sys.argv[1], sys.argv[2], float(sys.argv[3]), lambda x: None)
    for k in ("drc_before", "drc_after"):
        if isinstance(res.get(k), dict):
            res[k] = sum(res[k].values())
    print(json.dumps(res))
