import os, sys
sys.path.insert(0, ".")
os.environ["PCB_DBG"] = "1"; os.environ["PCB_E394_FANOUT"] = "1"
from router.fr_keepout.snap_ends import snap_dsn
snap_dsn(open("runs/builder/e392/karabas-with.dsn").read())
