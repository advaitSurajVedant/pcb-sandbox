"""usage: e385_opens_of.py <board> : open connections per net (top 12), via DRC."""
import sys, os, collections
sys.path.insert(0, "/home/advait/pcb-sandbox")
os.chdir("/home/advait/pcb-sandbox")
from router.bundle_finish import finish as F
d = F.drc(sys.argv[1])
c = collections.Counter(n for n, *_ in F.opens(d) or [])
print(sum(c.values()), len(c), c.most_common(12))
