import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tests")
import test_bigfirst_any as T
from router.place import bigfirst_any as G
d = T.synthetic()
big, size = G.big_parts(d)
print(sorted(big), {r: G.fp_class(p) for r, p in big.items()})
print(sorted(set(size.values())))
