import json,re,sys
B=sys.argv[1]
for t in ("off","on"):
    s=open(f"runs/builder/e279/d/{B}/{t}/run.log").read()
    j=s.split("\n")[0]
    try: d=json.loads(j)
    except Exception as e:
        print(t,"parse fail");continue
    print(t,"legal",d["legalize"]["passes"],d["legalize"]["deleted"],[h["shorts"] for h in d["legalize"]["history"]],"retry",d.get("retry"),"final",d.get("retry_final"),"total_s",d.get("total_s"))
