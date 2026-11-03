import json, os, pstats, io
T = os.environ.get("TMPDIR", "/tmp/claude-1000")
new = json.loads(open(T + "/lay.out").read().strip().splitlines()[-1])
old = json.load(open("runs/builder/e313/dry2/fr-work/lanes.json"))
ol = old["lanes"] if isinstance(old, dict) else old
def mm(ls):
    t = 0.0
    for l in ls:
        p = l["pts"]
        t += sum(((a[0]-b[0])**2 + (a[1]-b[1])**2) ** .5 for a, b in zip(p, p[1:]))
    return t
nn, on = sorted(l["net"] for l in new["lanes"]), sorted(l["net"] for l in ol)
st = io.StringIO()
pstats.Stats(T + "/lay.prof", stream=st).sort_stats("cumulative").print_stats(15)
tops = [l for l in st.getvalue().splitlines() if "lane_ribbon_lay" in l or "ncalls" in l][:8]
res = dict(lay_s_after=204, lay_s_before_dry2=290, laid_new=new["laid"], laid_old=sum(1 for g in old.get("groups", []) if g.get("laid")) if isinstance(old, dict) else None,
           nets_same=nn == on, n_new=len(nn), n_old=len(on), mm_new=round(mm(new["lanes"]), 1), mm_old=round(mm(ol), 1),
           group_times_s=[1.0, 3.7, 194.0, 194.0, 194.1, 194.2, 194.4, 198.0, 198.1], top=tops)
json.dump(res, open("runs/builder/e313/lay_profile.json", "w"), indent=1)
print({k: v for k, v in res.items() if k != "top"})
