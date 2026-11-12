"""E513 dry check: DSN built by the router for plain / E508-scoped / rings arms (short budget, we only read the DSN
and the info json). Usage: e513_dry.py exg|mppt|p8000 ... Writes runs/builder/e513/dry.json (one line per board/arm)."""
import json, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e513_launch as L
from router import e335_lay_search as e5

ARMS = {"plain": {}, "e508": {"PCB_E508": "1"}, "rings": {"PCB_E513": "1"}}
out = {}
for key in sys.argv[1:]:
    b = L.BOARDS[key]
    src, inp = e5.board_paths(b)
    for arm, extra in ARMS.items():
        wd = ROOT / "runs/builder/e513/dry" / (key + "-" + arm)
        shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
        shutil.copy(inp, wd / "input.kicad_pcb")
        for e in ("kicad_pro", "kicad_dru"):
            if (src / ("input." + e)).exists():
                shutil.copy(src / ("input." + e), wd / ("input." + e))
        env = L.make_env(key, "plain")
        for v in L.ARM_VARS:
            env.pop(v, None)
        env.update(extra)
        env.pop("PCB_STAGES", None)
        try:
            subprocess.run(L.argv_of(wd, wd / "routed.kicad_pcb", 20, 1), cwd=ROOT, env=env,
                           stdout=open(wd / "log.txt", "w"), stderr=subprocess.STDOUT, timeout=240)
        except Exception as ex:
            out[key + "/" + arm] = {"err": str(ex)[:60]}
            continue
        rec = {}
        for f in wd.rglob("*"):
            if f.is_file() and f.suffix in (".dsn", ".json", ".txt", ".log"):
                t = f.read_text(errors="replace")
                if f.suffix == ".dsn":
                    rec["dsn"] = str(f.relative_to(wd))
                    rec["rules_pad"] = t.count("(rule") if False else sum(1 for ln in t.splitlines() if "pad_" in ln and "clearance" in ln)
                for k in ("pads_with_local_clearance", "e506_margin_mm", "margin_mm", "e513", "e508"):
                    if k in t:
                        rec.setdefault("keys", {})[k] = rec.get("keys", {}).get(k, 0) + t.count(k)
        out[key + "/" + arm] = rec
Path(ROOT / "runs/builder/e513").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "runs/builder/e513/dry.json", "w"), indent=1)
print(json.dumps(out)[:1500])
