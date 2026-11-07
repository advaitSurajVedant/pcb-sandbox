"""Print per-board summary of E403 s3 run: trunk log line, autopsy counts, bundle score tail."""
import json
import sys
from pathlib import Path

base = Path("runs/builder/e403/run")
for b in sys.argv[1:]:
    d = base / b
    print("==", b, (d / "run.json").read_text() if (d / "run.json").exists() else "no run.json")
    for f in ("err.log", "log.json"):
        p = d / f
        if p.exists():
            ls = [l.strip()[:200] for l in p.read_text(errors="replace").splitlines() if "trunk" in l.lower()]
            print(f, "trunk lines:", len(ls), ls[:3])
    p = d / "autopsy.json"
    if p.exists():
        try:
            a = json.loads(p.read_text())
            print({k: v for k, v in a.items() if not isinstance(v, (list, dict))}, {k: len(v) for k, v in a.items() if isinstance(v, (list, dict))})
            for k in ("causes", "by_cause", "summary"):
                if k in a:
                    print(k, json.dumps(a[k])[:300])
        except Exception as e:
            print("autopsy err", e)
    p = d / "bundles.txt"
    if p.exists():
        ls = p.read_text().splitlines()
        print("bundles tail:", *[l[:200] for l in ls[-5:]], sep="\n  ")
