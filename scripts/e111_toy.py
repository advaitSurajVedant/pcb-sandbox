import os, sys, types
sys.path.insert(0, ".")
os.environ["BUNDLE_SHIFT_VIAS"] = "1"
class MP:
    def setenv(self, k, v): os.environ[k] = v
sys.modules["pytest"] = types.SimpleNamespace(importorskip=lambda m: __import__(m))
import tests.test_bundle_shift_vias as T
T.test_jog_around_via(MP())
print("ok")
