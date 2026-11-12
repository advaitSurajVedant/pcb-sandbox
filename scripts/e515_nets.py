import json
d = json.load(open("runs/builder/e515/diff.json"))
a, s = d["net_counts"]["A0"], d["net_counts"]["S1"]
more, less = [], []
for n in sorted(set(a) | set(s)):
    x, y = a.get(n, 0), s.get(n, 0)
    if y > x:
        more.append((n, x, y))
    elif x > y:
        less.append((n, x, y))
print("nets with more opens in S1:", more)
print("nets with fewer opens in S1:", less)
kk = [i for i in d["NEW"] if i["kk_blocker"]]
print("NEW with KK blocker:", [(i["net"], i["blockers"][:3]) for i in kk])
print("NEW wires-class:", sum(1 for i in d["NEW"] if i["class"] == "wires"), "free:", sum(1 for i in d["NEW"] if i["class"] == "free"))
