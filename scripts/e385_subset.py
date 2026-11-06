"""E385 s5: FR start count for a subset of nets in situ (other nets: one pin, no wires). usage: e385_subset.py <short> <chunk>"""
import sys, re, json
short_ = sys.argv[1]
K2 = int(sys.argv[2])
sys.argv = ["x", short_, "100000"]
src = open("scripts/e385_bisect.py").read().split("res = []")[0]
exec(src)
WIRE = re.compile(r'\(wire\s*\(path[^()]*\)\s*\(net ("[^"]*"|\S+)\)\s*\(type \w+\)\s*\)')
VIA = re.compile(r'\(via\s+("[^"]*"|\S+)\s+[-\d.]+\s+[-\d.]+\s*\)?\s*\(net ("[^"]*"|\S+)\)\s*(?:\(type \w+\))?\s*\)')
orig = text


def subset_text(sub):
    t = M.single_pin(orig, set(sub))
    i = t.index("(wiring")
    return t[:i] + WIRE.sub(lambda m: m.group(0) if m.group(1).strip('"') in sub else "", t[i:])


def run(sub):
    global text
    text = subset_text(set(sub))
    return start_count([])


if __name__ == "__main__":
    out = []
    for i in range(0, len(multi), K2):
        sub = multi[i:i + K2]
        out.append({"nets": sub, "fr": run(sub)})
        print(i, out[-1]["fr"], flush=True)
    json.dump(out, open("runs/builder/e385/s5_%s_subset.json" % short_, "w"))
    print("total", sum(o["fr"] or 0 for o in out))
