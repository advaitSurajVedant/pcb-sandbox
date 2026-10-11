task: pcb-bouu [measure] what the human's routing has on the connections the pin leaves open (RERUN)   status: done
did:
- Ran the data folder's fetch once (948 boards, 381 MB, exit 0) into runs/fixtures/ (git-ignored).
- Wrote scripts/open_conn_human.py (DRC unconnected items -> class vs human raw board), test, tables, README.
- Part A: 21 dev-v2 boards with T2<1, 923 open connections (c1); part B: the 17 ROUTER-BOUND pool boards, 296 (r1).
results (informational; runs/builder/open-conn-human/{README.md,conn.tsv,boards.tsv,summary.json}):
- A: ZONE-NET 49 on 13/21; NARROWER 7 on 1; SAME-RULES 842 on 18; HUMAN-OPEN 0; NO-REFERENCE 25 on 2. NO SINGLE CLUSTER.
- B: ZONE-NET 39 on 8/17; NARROWER 43 on 3 (41 on one board); SAME-RULES 213 on 12; HUMAN-OPEN 1. NO SINGLE CLUSTER.
- Router's input has no zone nodes on all 38 boards; human has zones on 36. Lead's zone hypothesis: not supported as a cluster.
- DRC count equals the row's unconnected_legal on 54 of 63 part A runs (Aleste 499 vs 673); label "own count".
files: scripts/open_conn_human.py, scripts/open_conn_human_extra.py, scripts/__init__.py, tests/test_open_conn_human.py,
  registry/runs/2026-10-11-builder-pcb-bouu-02.json
commands that worked: uv run python scripts/open_conn_human.py --part AB ; ... --summary ; tools/q uv run pytest -q tests/test_open_conn_human.py
dead ends: bash filter rejects $VAR / $(..) / env prefixes in one command: use literal paths and Write for scripts.
next: what a next step could aim at: the 842 + 213 SAME-RULES connections have no zone or width difference, so look at
  why Freerouting leaves them open (log ends name no reason; stage FR-STOP 9, BUDGET 5, DELETED 3) rather than at zones.
