# Handoff pcb-ncvwv (closed) + E579 launch (c1)
- E579 launched: `tools/gpu-run e579 uv run python router/e579_e2e_launch.py --go` -> job e579-20261208-102434 (one job, ~13 h). Poll: `tools/gpu-run --status e579-20261208-102434` (bare). pcb-7qpz8 stays open for the table (`--table`, control band in table.md).
- pcb-ncvwv closed. Table: runs/e599/driverino_pick.md. Script: scripts/e599_driverino_read.py.
- Findings:
  - The record's search DID try v4-spread2 (same sha a6d8ef42, value [0,11,4]). Pick check: [0,4,0], [0,4,0], [0,5,0].
  - Layouts of all 4 variants are identical in the record and the pick check. The only argv difference is --copper-contact, which changed no layout. So not (c).
  - (a) copper repair vs (b) load/time cannot be separated from stored files: per-variant pick values were not logged, only the winner. Record trials ran 254-257 s under load; pick trials 165-253 s alone.
- To separate a/b: re-route v4-spread2 alone with the repair off (GPU, not done).
- Referee's E599 word can use "a or b, not c": by the lead's reading that is "lost" (23 of 35, 1 lost), not "not measured".
