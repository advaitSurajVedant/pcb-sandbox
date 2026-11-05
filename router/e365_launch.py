"""E365 step 1 launcher (fixed args, for tools/gpu-run): 4 boards x 21 lays (default + 20 variants), 8 procs, cap 900 s.
Rows: runs/builder/e365/rows.jsonl. The lay patch is E365_VAR in router/fr_keepout/lane_ribbon_lay.py."""
import sys
import runpy

sys.argv = ["e365_s1.py", "--boards",
            "Aleste-520EX_aleste,karabas-nano_karabas-nano-revB,zx-sizif-512-ext_sizif512ext,KiCad-Library_Teensy_test_layout",
            "--procs", "8", "--cap", "900"]
runpy.run_path("scripts/e365_s1.py", run_name="__main__")
