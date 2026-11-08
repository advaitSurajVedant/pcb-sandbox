# Builder handoff (informational): E461, Aleste bus gap split by plan coverage
- Task pcb-8d4xj closed. Read: runs/builder/e461/read.md. No gpu job, no router change.
- Scripts: scripts/e461_cov.py (pair table), e461_dedup.py, e461_w.py, e461_chk.py. Tables: runs/builder/e461/rows.json, unique.json.
- Key check passed: 54 plan nets, 45 of 95 bundle nets matched, RAM chain plan 223 mm.
- Main finding: the autopsy's 5806 mm gap double counts chains. 60 pair rows are only 20 distinct net sets; the RAM chain's 15 pairs
  repeat the same 6 nets (202 mm each, 3036 mm of the 5806). Distinct-set gap is about 1992 mm.
- Coverage (pair-level / distinct sets): both nets planned 76% / 40% (795 mm); one 1% / 1%; none 23% / 59% (1168 mm).
- Both-planned pairs: plan side by side 7351 mm < final 11614 < designer 15833. The plan covers 30-40% of each run and Freerouting
  extends it; nothing is lost after Freerouting. I did not trace corridor or layer per pair beyond the length comparison.
- Stop rule (>=60% of gap on both-planned pairs laid apart): not met on distinct sets, so no ribbon version. Lesson: plan lever on Aleste is small.
- For the lead: fix the headline bundle measure to count distinct net sets (tools/ is human-owned, so by RFC); decide whether
  extending plan coverage to D25-D70 and D62-D89 (about 1170 mm) is worth a trial.
