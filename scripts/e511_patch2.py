p='router/e511_launch.py'; s=open(p).read()
s=s.replace('board_bus_plan(fin, arm + "-final"), "e492_" + arm + "_final")','board_bus_plan(fin, full + "-final"), "e511_" + full + "_final")')
s=s.replace('board_bus_plan(f, arm + "-import"), "e492_" + arm + "_import")','board_bus_plan(f, full + "-import"), "e511_" + full + "_import")')
s=s.replace('            if True:\n                cr = crossers','            if arm in BUS_DIR:\n                cr = crossers')
# dry: replace main dry block
i=s.index('    if dry:\n        info = {}'); j=s.index('    with ThreadPoolExecutor')
new='''    if dry:
        info = {}
        for a_ in arms:
            r = one(a_)
            k = a_[0]
            if k == "A":
                pl = json.load(open(ROOT / "data/trunks" / (KEY + ".json")))
            else:
                pf = make_plan(k)
                pl = json.load(open(pf))
                info[a_ + "_planned"] = plan_stats(pf)
            info[a_] = dict(env=r["env"], fixed_plan_items=sum(1 for x in pl["segments"] + pl.get("vias", []) if x.get("type") == "fix"),
                            kk_vias=sum(1 for v in pl.get("vias", []) if v["net"] in KK),
                            kk_types=sorted({x.get("type") for x in pl["segments"] if x["net"] in KK}))
        tot = sum(budget() for _ in arms)
        info["eta"] = dict(budget_s_per_arm=budget(), runs=len(arms), jobs=jobs, hours=round(tot / min(jobs, len(arms)) / 3600, 2))
        (OUT / "s1_dry.json").write_text(json.dumps(info, indent=1))
        print(json.dumps(info)[:1800])
        sys.exit(0)
'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
