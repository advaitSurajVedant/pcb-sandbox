exec(open("scripts/e149_s2.py").read().split("thr = json.load")[0])
import collections
for n in ["kitspace_120-channel-test-board","kitspace_PSLab"]:
    g["part"][n]="eval"; rs=g["board_rows"](n)
    print(n, ns["fx"](rs[0]))
    for k in ["pads_top","pads_bottom","in_bundle","order_one_layer","crossings","board_conns","bundle_size","common_side"]:
        c=collections.Counter(str(r[k]) for r in rs); print(" ",k,dict(c.most_common(4)))
