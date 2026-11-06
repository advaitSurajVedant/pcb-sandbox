import re, glob
out = []
for f in sorted(glob.glob("runs/builder/e385/s2work/*/w?/fr.log")):
    t = open(f).read()
    m = re.search(r"started with (\d+) unrouted nets.*?\((\d+) unrouted", t)
    out.append(f.split("s2work/")[1].replace("/fr.log", "") + " " + (f"start {m.group(1)} -> end {m.group(2)}" if m else "n/a"))
print("\n".join(out))
open("runs/builder/e385/s2_frstats.txt", "w").write("\n".join(out) + "\n")
