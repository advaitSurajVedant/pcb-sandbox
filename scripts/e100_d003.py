"""E100 D003 (measure only): rerun the E066 bundle finisher (router.bundle_finish.finish) on Router v40's stored end board
of one board, log every try, and say per open net why it was not freed. usage (system python, pcbnew):
e100_d003.py <short board name> <budget_s> | sum.
Outcome per net (last event of its tries): freed | walled (no path even through bundles: reach walled/capped) |
bundle_no_shift_helps (a bundle blocks; every shift left it blocked or walled: shift collides / still blocked) |
shift_free_drc_rejected (a shift made the path free, but DRC got worse or the open count did not drop) | not_tried (time).
Autopsy class of the net's opens (wires/free/via/walled) is joined from runs/autopsy/.../<board>.json."""
import collections
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
AUT = ROOT + "/runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/"
O = ROOT + ("/runs/builder/e101/" + os.environ.get("E101_TAG", "base") + "/" if os.environ.get("E101_TAG") else "/runs/builder/e100/d003/")
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator"}


def one(short, budget):
    from router.bundle_finish.finish import finish
    f = [x for x in glob.glob(AUT + "pcbench__*.json") if NAMES[short] in x][0]
    a = json.load(open(f))
    os.makedirs(O, exist_ok=True)
    ev = []
    res = finish(ROOT + "/" + a["routed"], O + short + ".kicad_pcb", float(budget), ev.append, window=bool(os.environ.get("E101_WINDOW")))
    json.dump(ev, open(O + short + ".events.json", "w"))
    by = collections.defaultdict(list)
    for e in ev:
        by[e["net"]].append(e)
    out = {}
    for it in a["list"]:
        n = it["net"]
        evs = by.get(n, [])
        if not evs:
            o = "not_tried"
        elif any(e.get("kept") for e in evs):
            o = "freed"
        elif any(e.get("reach") == "free" and e.get("kept") is False for e in evs):
            o = "shift_free_drc_rejected"
        elif all(e.get("reach") in ("walled", "capped") for e in evs) and "shift" not in evs[0]:
            o = "walled"
        else:
            o = "bundle_no_shift_helps"
        out.setdefault(it["class"], collections.Counter())[o] += 1
    r = dict(board=short, finish={k: res.get(k) for k in ("before_unconn", "after_unconn", "tried", "kept", "seconds", "shift_vias")},
             by_class={k: dict(v) for k, v in out.items()})
    json.dump(r, open(O + short + ".json", "w"), indent=1)
    print(json.dumps(r))


def summ():
    tot = {}
    for s in NAMES:
        p = O + s + ".json"
        if os.path.isfile(p):
            tot[s] = json.load(open(p))
    json.dump(tot, open(ROOT + "/runs/builder/e100/d003.json", "w"), indent=1)
    for s, r in tot.items():
        print(s, r["finish"], r["by_class"].get("wires"))


if __name__ == "__main__":
    summ() if sys.argv[1] == "sum" else one(sys.argv[1], sys.argv[2])
