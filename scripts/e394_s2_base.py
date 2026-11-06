import json,sys
for v in ("57","61"):
    d=json.load(open(f"scoreboard/reports/fr-keepout-v{v}.json"))
    print(v, type(d).__name__, list(d)[:12] if isinstance(d,dict) else len(d))
    s=json.dumps(d)
    for b in ("karabas","Aleste"):
        i=s.find(b); print(b, s[max(0,i-100):i+500] if i>=0 else None)
