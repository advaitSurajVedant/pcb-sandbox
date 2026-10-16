"""print the fallback / fr_ripup parts of v29 route logs: owner_v29_log.py <route dir> ..."""
import re
import sys

for d in sys.argv[1:]:
    t = open(d + "/log.txt").read()
    print(d[-45:])
    for k in ("fallback", "fr_ripup"):
        m = re.search(r'"%s": \{.{0,800}' % k, t)
        print(" ", k, m.group(0)[:800] if m else None)
