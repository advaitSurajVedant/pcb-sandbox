"""E555 offline: DSN diff with PCB_DRU_NECK on vs off over the dev boards. Prints a JSON summary; details in runs/builder/e555/diff.json."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import kicad_py, sexpr  # noqa: E402
from router.fr_keepout import dru_neck  # noqa: E402

suite = ROOT / "runs/suites/dev-v2-rs2"
res = {}
for d in sorted(suite.iterdir()):
    inp = d / "input.kicad_pcb"
    if not inp.exists():
        continue
    try:
        w = dru_neck.widths(inp.with_suffix(".kicad_dru"))
        if not w:
            res[d.name] = {"rules": 0, "changed": False}
            continue
        tmp = Path(tempfile.mkdtemp(dir=ROOT / "runs/builder"))
        b = tmp / "board.kicad_pcb"
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if inp.with_suffix(ext).exists():
                shutil.copyfile(inp.with_suffix(ext), b.with_suffix(ext))
        kicad_py.run("export-dsn", b, tmp / "board.dsn")
        t0 = (tmp / "board.dsn").read_text()
        t1, info = dru_neck.apply(t0, sexpr.parse_file(inp), inp)
        res[d.name] = {"rules": len(w), "changed": t1 != t0, "nets": {k: v["narrow_mm"] for k, v in info.get("nets", {}).items()}}
        shutil.rmtree(tmp)
    except Exception as e:  # noqa
        res[d.name] = {"error": str(e)[:100]}
out = ROOT / "runs/builder/e555"
out.mkdir(parents=True, exist_ok=True)
(out / "diff.json").write_text(json.dumps(res, indent=1))
ch = {k: v for k, v in res.items() if v.get("changed") or "error" in v}
print(json.dumps({"boards": len(res), "with_rules": sum(1 for v in res.values() if v.get("rules")), "changed_or_error": ch}, indent=None)[:1500])
