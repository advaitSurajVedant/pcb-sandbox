"""E100: which layer names the oracle returns, and the layers of the core input, per board."""
import collections
import sys
sys.path.insert(0, ".")
from router.bundle_core import corridor
import re
for b in ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]:
    corridor.SRC["path"] = f"runs/builder/e077/run/{b}/arm0/input.kicad_pcb"
    ol = corridor._oracle_layers()
    t = open(corridor.SRC["path"]).read()
    ly = re.findall(r'\n\t\t\(\d+ "([^"]+)" signal', t)
    print(b, dict(collections.Counter(ol.values())), "signal layers", ly)
