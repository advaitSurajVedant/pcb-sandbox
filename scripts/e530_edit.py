import json
from pathlib import Path
p = Path("router/fr_keepout/trunk_fix.py")
s = p.read_text()
old = '    if os.environ.get("PCB_E329") != "1":\n        return None\n    if os.environ.get("PCB_E383")'
new = ('    if os.environ.get("PCB_E329") != "1":\n        return None\n'
       '    if os.environ.get("PCB_E530_NOTRUNK") == "1":  # E530 (v70): no stored trunk plan -> no trunk wire laid before Freerouting\n        return None\n'
       '    if os.environ.get("PCB_E383")')
if "PCB_E530_NOTRUNK" not in s:
    assert old in s
    p.write_text(s.replace(old, new, 1))

Path("router/fr_keepout/v70.py").write_text('''"""fr-keepout-v70 entry point (E530): v69 (v63 env + PCB_E513 pad rings) with the stored bus trunks turned off by one flag,
PCB_E530_NOTRUNK=1 (trunk_fix.plan_for returns no plan, so no trunk wire is laid before Freerouting). Nothing else
differs from v69: no necks (PCB_NECK_WALLED unset), no E394 snap/stubs (those are v64).
CLI = fr_keepout's: python -m router.fr_keepout.v70 <input> <output> <budget_s> <seed> [flags...]"""
import os
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = {"PCB_WITH_RULES": "1", "PCB_E190": "1", "PCB_E329": "1", "E329_PLAN_DIR": str(ROOT / "data/trunks"), "PCB_E513": "1",
            "PCB_E530_NOTRUNK": "1"}


def main():
    for k, v in DEFAULTS.items():
        os.environ.setdefault(k, v)
    runpy.run_module("router.fr_keepout.__main__", run_name="__main__")


if __name__ == "__main__":
    main()
''')
c = json.load(open("router/candidates/fr-keepout-v64.json"))
c["id"] = "fr-keepout-v70"
c["version"] = 70
c["command"] = [x.replace("v64", "v70") for x in c["command"]]
c["note"] = ("v70 (E530): v69 (v63 env + PCB_E513 pad rings) with the stored bus trunks off (PCB_E530_NOTRUNK=1). "
             "router.fr_keepout.v70 sets PCB_WITH_RULES, PCB_E190, PCB_E329, E329_PLAN_DIR=data/trunks, PCB_E513, PCB_E530_NOTRUNK itself. No necks, no E394.")
json.dump(c, open("router/candidates/fr-keepout-v70.json", "w"))
