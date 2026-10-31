"""E253: remove from <out> every segment also in <graft input> (same ends, layer).
usage: e253_strip.py <graft input> <out> <dst>"""
import re
import sys

PAT = re.compile(r"\n\t\(segment\n.*?\n\t\)", re.S)


def key(b):
    s = re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", b)
    e = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", b)
    lay = re.search(r'\(layer "?([\w.]+)"?\)', b)
    p = tuple(sorted([(round(float(s[1]), 3), round(float(s[2]), 3)),
                      (round(float(e[1]), 3), round(float(e[2]), 3))]))
    return p, lay[1]


tin = open(sys.argv[1]).read()
tout = open(sys.argv[2]).read()
ks = {key(m[0]) for m in PAT.finditer(tin)}
n = 0


def rep(m):
    global n
    if key(m[0]) in ks:
        n += 1
        return ""
    return m[0]


res = PAT.sub(rep, tout)
open(sys.argv[3], "w").write(res)
print({"graft_segs": len(ks), "removed": n})
