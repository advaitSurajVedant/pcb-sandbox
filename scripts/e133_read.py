"""E133: compare E131 and E133 core runs. Prints counts + first conflicts of dropped ribbons."""
import collections
import json
import re

d = "runs/builder/e129/"
for t in ("131", "133"):
    line = open(d + "run_e%s.log" % t).read().splitlines()[2]
    keys = ("drawn", "dropped_clear", "stub_fail_head", "stub_fail_tail", "ribbon_conns", "lane_conns", "direct_conns", "via_conns", "e121_laid", "e133", "e133_layer_mismatch", "left_reasons")
    out = {}
    for k in keys:
        m = re.search(r'"%s": (\{[^}]*\}|[0-9]+)' % k, line)
        out[k] = json.loads(m.group(1)) if m else None
    print(t, out)
    txt = open(d + "run_e%s.log" % t).read()
    for m in re.finditer(r"[^\n]*(?:core|laid|written)[^\n]*", txt):
        s = m.group(0)
        if "Debug" not in s and "groups" not in s:
            print("  ", s[:200])
            break
dump = [json.loads(x) for x in open(d + "dump133.jsonl")]
r = [x for x in dump if x["kind"] == "ribbon"]
print(len(dump), len(r), list(dump[0].keys()))
seen = collections.defaultdict(list)
for x in r:
    seen[x.get("conn")].append(x)
for c, xs in list(seen.items())[:6]:
    print(c, [(x["type"], x["layer"], str(x.get("other", ""))[:40]) for x in xs[:3]])
