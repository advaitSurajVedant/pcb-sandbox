"""Print Freerouting pass summary of each s3 window log: start unrouted -> end unrouted, passes."""
import re, sys, glob
for f in sorted(glob.glob("runs/builder/e385/s3work/*/w*/fr.log")):
    t = open(f, errors="replace").read()
    st = re.findall(r"stage started .* for (\d+) unrouted", t)
    ps = re.findall(r"pass #(\d+) .* completed in ([\d.]+) seconds with score [\d.]+ \((\d+) unrouted and (\d+) violations", t)
    print(f.split("s3work/")[1][:-7], "start", st[:1], "passes", len(ps), "last", ps[-1][2:] if ps else None, "t", ps[-1][1] if ps else None)
