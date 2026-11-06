"""usage: e385_pernet.py <short> <from> <to> : FR start count per single net in situ, next to island counts."""
import sys, json
a, b_ = int(sys.argv[2]), int(sys.argv[3])
short0 = sys.argv[1]
sys.argv = ["x", short0, "30"]
exec(open("scripts/e385_subset.py").read().split('if __name__')[0])
isl = {r["net"]: r for r in json.load(open("runs/builder/e385/s5_%s_islands.json" % short0))}
for n in multi[a:b_]:
    c = run([n])
    r = isl.get(n.replace("_", "/")) or {}
    print(n[:30], "fr", c, "strict", r.get("strict"), "loose", r.get("loose"), "kicad", r.get("kicad_open"), "pads", r.get("pads"), "trk", r.get("trk"), flush=True)
