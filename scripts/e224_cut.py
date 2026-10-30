"""E224 step1: re-cut crossings for all split boards into runs/builder/e224/<board>.json. usage: e224_cut.py [workers]"""
import importlib.util, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
OUT = Path("runs/builder/e224")


def one(n):
    f = OUT / (n + ".json")
    if f.exists():
        return n, json.load(open(f))
    try:
        spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
        A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
        from router.crossfeat import crossings
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        res = {"board": n, "bundles": len(found), "rows": []}
        if found:
            res["rows"] = crossings(A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n)), found, A._is_power)
        f.write_text(json.dumps(res))
        return n, res
    except Exception as e:
        return n, {"board": n, "error": str(e)[:200]}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for k in ("train", "val", "test") for n in sp[k] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    kb = "karabas-nano_karabas-nano-revB"
    if kb not in names:
        names.append(kb)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = dict(ex.map(one, names))
    err = [r for r in res.values() if "error" in r]
    print(json.dumps({"boards": len(res), "errors": len(err), "rows": sum(len(r.get("rows", [])) for r in res.values()), "first_err": err[:1]}))
