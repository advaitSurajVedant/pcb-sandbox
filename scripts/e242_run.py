"""E242 launcher: uv run python scripts/e242_run.py <board short name> <M|R|N> [nearest_k]
Writes runs/builder/e242/<board>-<arm>/ and prints one JSON line (also in info.json)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from router.learn.viaspot import finisher as F  # noqa: E402

AUT = Path("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2")
EV = Path("runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2")
NAMES = {"pslab": "pcbench__kitspace_PSLab", "120": "pcbench__kitspace_120-channel-test-board", "aleste": "pcbench__Aleste-520EX_aleste"}


def main():
    F.NO_RIP = True  # step 2: no rip
    F.PRUNE = True  # step 4: spot shift + dangling prune
    bid = NAMES[sys.argv[1]]
    arm = sys.argv[2]
    k = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    d = json.load(open(AUT / (bid + ".json")))
    budget = d["runtime_s"]
    job = min(0.10 * budget, 400.0)  # step 4: call cap 560 s incl. scoring
    s0 = EV / bid / "s0"
    routed = s0 / "routed.kicad_pcb"
    base = s0 / "fr-work/board.kicad_pcb"
    inp = s0 / "fr-work/input.kicad_pcb"
    work = Path("runs/builder/e242").resolve() / f"s4-{sys.argv[1]}-{arm}"
    only = None
    if k:
        def only(opens):
            if len(opens) <= k:
                return opens
            # k opens nearest each other: grow from the open whose k-th neighbour is closest
            mid = [((o["a"][0] + o["b"][0]) / 2, (o["a"][1] + o["b"][1]) / 2) for o in opens]
            best = None
            for i, m in enumerate(mid):
                ds = sorted(((m[0] - x) ** 2 + (m[1] - y) ** 2) ** 0.5 for x, y in mid)
                if best is None or ds[k - 1] < best[0]:
                    best = (ds[k - 1], i)
            m = mid[best[1]]
            idx = sorted(range(len(opens)), key=lambda j: (mid[j][0] - m[0]) ** 2 + (mid[j][1] - m[1]) ** 2)[:k]
            return [opens[j] for j in idx]
    info = F.finish(routed, inp, base, work, arm, job, 0, only)
    info.update(board=sys.argv[1], budget_s=round(budget), job_s=round(job), opens_total_before=d["opens"])
    (work / "info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps(info, default=str))


main()
