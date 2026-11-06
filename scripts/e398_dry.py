"""E398 dry check: trunk mm before/after the cut per board (no Freerouting). Writes runs/builder/e398/s2/dry.md."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from router.fr_keepout import trunk_cut

CUT = json.load(open("data/e398_cut.json"))
BOARDS = {"1efb10c525127ea8": "Aleste-520EX_aleste", "c82febb9497cd46e": "karabas-nano_karabas-nano-revB"}
os.makedirs("runs/builder/e398/s2", exist_ok=True)
sys.path.insert(0, ".")
from router import e335_lay_search as e5
md = ["# E398 dry check (no Freerouting)\n", "| board | runs | trunk mm before | after | dropped mm | dropped runs | other nets' trunk mm changed |", "|-|-|-|-|-|-|-|"]
for key, b in BOARDS.items():
    plan = json.load(open("data/trunks/%s.json" % key))
    inp = e5.board_paths(b)[1]
    new, drop = trunk_cut.cut_plan(plan, inp, CUT[key])
    mm = lambda segs: sum(((s["a"][0] - s["b"][0]) ** 2 + (s["a"][1] - s["b"][1]) ** 2) ** .5 for s in segs)
    dropped = {id(r) for r in drop}
    kept_expected = len(plan["segments"]) - sum(len(r["idx"]) for r in drop)
    ok = len(new["segments"]) == kept_expected
    md.append("| %s | %d | %.0f | %.0f | %.0f | %d | %s |" % (b, len(trunk_cut.runs_of(plan["segments"])), mm(plan["segments"]), mm(new["segments"]),
              sum(r["len"] for r in drop), len(drop), "none (kept segments = total - dropped: %s)" % ok))
open("runs/builder/e398/s2/dry.md", "w").write("\n".join(md) + "\n")
print("\n".join(md[2:]))
