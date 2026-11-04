"""E333 table: per board and arm, partial score, autopsy causes, bundle score tail, trunk lines. Prints compact."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e333"
for b in sorted(R.iterdir()):
    for arm in ("plain", "whole"):
        d = b / arm
        try:
            p = json.loads((d / "partial.json").read_text())
        except Exception as e:
            p = {"err": str(e)[:40]}
        try:
            a = json.loads((d / "autopsy.json").read_text())
            keys = {k: a[k] for k in a if k in ("causes", "open", "shorts", "by_cause", "n_open", "drc")}
        except Exception as e:
            keys = {"err": str(e)[:40]}
        bt = (d / "bundles.txt").read_text().strip().splitlines()[-3:] if (d / "bundles.txt").exists() else []
        print(b.name[:12], arm, {k: p.get(k) for k in ("connections", "done", "live", "dead")}, json.dumps(keys)[:200])
        print("   ", " | ".join(x.strip()[:110] for x in bt))
        txt = (d / "log.json").read_text() + (d / "err.log").read_text()
        for m in re.findall(r"E329 trunk plan:[^\n]*", txt)[:1]:
            print("   ", m[:100])
