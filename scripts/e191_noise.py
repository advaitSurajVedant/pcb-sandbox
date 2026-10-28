"""E191: run-to-run noise of one-run open counts. Router v40 via scripts/e185_viacost.one(), same rules/budget as E185.
Boards (6 gap boards of E185). Arms: default r1,r2 (the E185 row is default r0), explicit 50 r1 (Freerouting's own
default via_costs=50, see router/fr_keepout/e143_settings.py), 100 r1,r2 (the E185 row is 100 r0). 30 runs.
usage: e191_noise.py run [P=12]            -> all jobs, longest first, resumable
       e191_noise.py one <board> <arm> <rep> [budget_s]
Out: runs/builder/e191/r<rep>/rows/<board>__<arm>.json (and work/)."""
import importlib.util, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
OUT = root / "runs/builder/e191"
BOARDS = ["draco_draco", "FMCW_RADAR_Radar_MCU", "HW-ESP8266_Roomba_ESP8266_Roomba_panel_x_3", "cnlohr_wiflier_B",
          "Lys_Lys", "kitspace_ardfpga"]
ARMS = [("default", 1), ("default", 2), ("50", 1), ("100", 1), ("100", 2)]   # (cost arg, rep)


def mod(rep):
    s = importlib.util.spec_from_file_location(f"e185v_{rep}", root / "scripts/e185_viacost.py")
    m = importlib.util.module_from_spec(s)
    sys.modules[s.name] = m
    s.loader.exec_module(m)
    m.OUT = OUT / f"r{rep}"
    return m


def budgets():
    return {r[0]: r[2] for r in json.load(open(root / "runs/builder/e185/plan.json"))}


def one(board, arm, rep, budget=None):
    return mod(rep).one(board, arm, budget or budgets()[board])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "one":
        r = one(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else None)
        print(json.dumps({k: r.get(k) for k in ("board", "cost", "opens", "shorts", "drc", "vias", "runtime_s", "fr_args", "error")}))
    else:
        P = int(sys.argv[2]) if len(sys.argv) > 2 else 12
        b = budgets()
        jobs = sorted(((x, a, r) for x in BOARDS for a, r in ARMS), key=lambda j: -b[j[0]])
        with ThreadPoolExecutor(P) as ex:
            res = list(ex.map(lambda j: one(*j), jobs))
        print(json.dumps({"done": len(res), "errors": sum(1 for x in res if "error" in x)}))
