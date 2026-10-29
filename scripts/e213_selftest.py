"""E213: runs tests/test_guided.py's checks with the system python (pcbnew lives there, pytest does not)."""
import sys, types
sys.path.insert(0, 'router/core'); sys.path.insert(0, 'router/escape')
pt = types.ModuleType('pytest')
pt.importorskip = lambda n: None
pt.mark = types.SimpleNamespace(parametrize=lambda *a, **k: (lambda f: f))
sys.modules['pytest'] = pt
sys.path.insert(0, 'tests')
import test_guided as T, guided as G
class MP:
    def setattr(self, o, n, v): setattr(o, n, v)
T.test_via_move_crosses_wall('c', MP())
orig = G._lib
T.test_via_move_crosses_wall('py', MP())
G._lib = orig
T.test_via_refused_in_band(MP())
G._lib = orig
T.test_hole_rule_reads_pad_clearance()
print('4 checks passed')
