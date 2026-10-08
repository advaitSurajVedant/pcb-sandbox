title: Self-test: use a private temp dir instead of wiping runs/tmp (false FAIL + deletes agents' scratch files)
author: supervisor
status: accepted
problem: In cycle 20261007-154108-c1, tools/selftest.py reported
  `FAIL test_guard_blocks_big_reads_and_foreign_writes: IsADirectoryError(21, 'Is a directory')`
  (runs/state/health-20261007-154108-c1.json). Cause: in its `finally:` block the test runs
  `for p in tmp.glob("*"): p.unlink()` on the shared runs/tmp/. The builder (pcb-0b8, 15:48-15:51) left scratch
  there: runs/tmp/chk.py and the directory runs/tmp/b/ (33 synth boards, 1.3 MB). unlink() on b/ raises, so the
  test fails before its write-area checks run. The guard is fine: the supervisor ran the skipped assertions by
  hand (all 8 write cases, the role-subagent case and the big-read case behave as expected).
  Two more effects: (1) this FAIL repeats every cycle while any directory is in runs/tmp/, so it calls the
  supervisor every cycle for nothing; (2) when it doesn't fail, the loop deletes every file any role keeps in
  runs/tmp/, which is in every role's write area. Nothing tells roles that runs/tmp/ is reserved.
proposal: 1. tools/selftest.py, test_guard_blocks_big_reads_and_foreign_writes (lines 118 and 131-133). The same
  edit applies to the copy embedded in tools/pcb (lines 4754 and 4767-4769) and START_HERE.md (near line 3657):
      -    tmp = ROOT / "runs/tmp"
      +    tmp = ROOT / "runs/tmp/selftest"
           tmp.mkdir(parents=True, exist_ok=True)
      ...
           finally:
      -        for p in tmp.glob("*"):
      -            p.unlink()
      +        shutil.rmtree(tmp, ignore_errors=True)
  (shutil is already imported at tools/selftest.py:9.)
  2. One-time, until 1 lands (builder scratch from closed bead pcb-0b8; the real boards are in data/):
      rm -rf runs/tmp/b runs/tmp/chk.py runs/tmp/b.kicad_pcb
expected effect: tiers: none. Tokens: no supervisor run each cycle for a false self-test FAIL (this one used
  about $0.7). Risk: none. The test only touches its own directory and no longer deletes other roles' files.
verify: `python3 tools/selftest.py` passes with a directory in runs/tmp/ (e.g. `mkdir runs/tmp/x`), and
  runs/tmp/x still exists afterwards.
rollback: git revert the edit.
decision: accepted by the human on 2026-10-07
