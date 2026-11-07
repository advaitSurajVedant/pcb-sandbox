import json
out = ["# E411 s1: lift the neighbour nets the unlaid nets hit, re-lay all (informational)", "",
       "| sq | baseline unlaid (E410) | todo now | unlaid after | neighbours lifted | neighbours lost | KiCad opens untouched | E410 after | E411 after | new DRC | best order | orders |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for i in (0, 1, 2):
    a = json.load(open("runs/builder/e410/w%d.json" % i)); b = json.load(open("runs/builder/e411/w%d.json" % i))
    out.append("| w%d | %d | %d | %d | %s | %s | %d | %d | %d | %s | %s | %s |" % (
        i, len(a["todo"]) - a["laid"], b["todo_n"], len(b["unlaid"]), b["nb"], b["nb_lost"], b["base_open"],
        a["kicad_unrouted_after"], b["kicad_unrouted_after"], b["new_drc"] or "0", b["best"], b["orders"]))
    out.append("  unlaid: %s" % b["unlaid"])
open("runs/builder/e411/s1.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
