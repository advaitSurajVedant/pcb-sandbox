import json, sys, glob
for p in sorted(glob.glob(sys.argv[1] + "/s*/log.txt")):
    for l in open(p):
        if l.startswith('{"router"'):
            j = json.loads(l)
            print(p.split("work/")[1][:12], j.get("freerouting_exit"), j.get("fr_final"), j.get("freerouting_cap_s"),
                  j.get("retry"), j.get("total_s"), j.get("fallback_start_s"), j.get("budget_s"))
