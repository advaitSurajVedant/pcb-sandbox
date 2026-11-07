import os, sys
sys.path.insert(0, os.getcwd())
os.environ["PCB_E398_CUT"] = os.path.abspath("data/e398_cut.json")
from router.fr_keepout import v65, trunk_cut
from router import e335_lay_search as e5
v65_cut = os.environ["PCB_E398_CUT"]
inp = e5.board_paths("karabas-nano_karabas-nano-revB")[1]
print("v65 default env:", str(v65.ROOT / "data/e398_cut.json"))
print(trunk_cut.apply("data/trunks/c82febb9497cd46e.json", inp))
