# Builder handoff (informational): E460 step 1, why the lay skips Aleste's top-gap bundles
- Task pcb-2tpri closed. Read: runs/builder/e460/read.md. No gpu job (offline lay took 100 s).
- Scripts: scripts/e460_run.sh (lay with reason log), e460_patch.py (applied the log), e460_read.py, e460_peek*.py.
- Code: router/fr_keepout/lane_ribbon_lay.py now has an inert reason log behind E460_LOG=1 (search outcomes, exact-check kind, pad, depth);
  default behaviour unchanged. The plan lay is lane_ribbon_lay, not chain_trunk.py (older E321 script).
- Result: stop rule gives "no rule dominates". Lay: 57 groups, 44 laid, 12 no_path, 1 short_blocked.
  - Top 10 gap rows are 5 distinct net sets (D9..D15 rows share 6 nets).
  - Only D30-X1 (221 mm) fails in its own group: exact pad check at X1 pad A10 (0.09 mm, 4.2 mm out) plus 7 end_blocked.
  - D25-D70 (300) and D62-D89 (283): own groups laid; hit via D30-D31 group g38 (pin entry, pad D3118, depth 0.88 at 0.4 mm).
  - D31-D89 and the D9-D15 chain: laid; only D1-D9 groups fail (exhausted / end_blocked).
  - All 13 failed groups: pad check 6, lane-lane 2, search failures 5 (D65-D79 max_pops, run 174 mm).
- Caveats: bundle mm sums over chain neighbours, so the gap can't be pinned to one group; data/trunks-v62 plan mm came out 0 (net-name mismatch);
  loss after the lay (planned then lost) not split.
- Next for lead: name D30-X1 and D30-D31 g38 as the two rules; step 2 could split loss by stage for the laid groups (needs a PCB_STAGES scorer run).
