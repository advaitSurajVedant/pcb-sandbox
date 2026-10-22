---
name: pin37-move
description: pcb-l0hq step 2a DONE 10-22: pin_v37.json + RELEASES pin37 line (c1d0aefe); NEXT 2b launch js-v5 on place-v2-rs2 under e11 with pin37
metadata:
  type: project
---
Step 2a (cycle 20261022-040123): runs/referee/pcb-l0hq/make_pin_spec.py [--check] [--tree] writes pin_v37.json
(sha 4c79fe8d): v37 cf3c429b, eval_commit 6be720d, 300 s, seed 0, pin34 command + --dangling-clean.
RELEASES `pin37 c1d0aefe c1d0aefe docs/PCB_PROVISIONAL_CHAMPION.md`; champions.json placement pin still pin34.

**Why:** runs/ is git-ignored (.gitignore `/runs/`), so a pin file never has a commit; the RELEASES line names the
commit its sources live in (pin34 named step A's). An eval/ test file would break e11_tree_rule's 1558-file pin, so
pin tests go in scoreboard/tests/.
**How to apply:** 2b launch = copy args of `tools/gpu-run --status e10-js5-r1-20261021-171303` (no cmd.txt in the run
folder), swap run id to joint-search-v5-place-v2-rs2-e11-pin37-r1 and --pin-spec to pin_v37.json; launch bare; defer.
Then step 3 report vs pin34 r1 (19/35, 11/7/1), wide-net opens per unclean board. Related: [[provisional-champions]].
