"""E385 s5: every net down to one pin; keep wires only for a net subset; FR's start count then measures the
wire-fragment 'unrouted' items of that subset. usage: e385_wires.py <short> [chunk]"""
import sys, re, json
short_ = sys.argv[1]
K2 = int(sys.argv[2]) if len(sys.argv) > 2 else 30
sys.argv = ["x", short_, "100000"]
src = open("scripts/e385_bisect.py").read().split("res = []")[0]
exec(src)
base_txt = M.single_pin(text, set())
WIRE = re.compile(r'\(wire\s*\(path[^()]*\)\s*\(net ("[^"]*"|\S+)\)\s*\(type \w+\)\s*\)')


def only_wires(sub):
    i = base_txt.index("(wiring")
    head, wr = base_txt[:i], base_txt[i:]
    return head + WIRE.sub(lambda m: m.group(0) if m.group(1).strip('"') in sub else "", wr)


out = []
orig = text
for i in range(0, len(multi), K2):
    sub = set(multi[i:i + K2])
    text = only_wires(sub)
    c = start_count([])
    out.append({"nets": sorted(sub), "fr": c})
    print(i, c, flush=True)
text = orig
json.dump(out, open("runs/builder/e385/s5_%s_wires.json" % short_, "w"))
print("total", sum(o["fr"] or 0 for o in out))
