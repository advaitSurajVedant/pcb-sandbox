import sys, glob
sys.argv = ["x", "karabas", "gated"]
exec(open("scripts/e288_s1.py").read().split("out = {")[0])
for s in sorted(glob.glob(str(E / arm / "stages/*.kicad_pcb"))):
    ls, n = lane_stats(s)
    print(s[-22:], round(sum(v["laid"] for v in ls.values())), round(sum(v["kept"] for v in ls.values())))
