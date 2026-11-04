import json, glob
for f in glob.glob("data/trunks-trial/*.json"):
    d = json.load(open(f)); print(d["board"][-20:], d["stats"])
for b in ("karabas", "p8000", "pslab"):
    d = json.load(open(f"runs/builder/e326/{b}/lay.json")); print(b, str(d)[:200])
