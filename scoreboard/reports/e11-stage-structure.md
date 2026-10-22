# e11 staged: the structure score shown in every row, counting for nothing (pcb-nc4l step 3, 2026-10-21)

In short: the scorer's next release (e11) is in the main tree and waits for the owner's eval/VERSION bump. It adds one
field to every scored row of the two rule-set suites, the tidiness score against the designer's board, and changes no
tier, no clean status, no comparison. Re-scoring the 91 stored e10 rows without routing gave every tier and every
stored detail identical. Nothing counts as e11 until the bump; e10 runs still run from e10's release worktree.

## Staged (eval/)
- eval/structure.py: scoreboard/tools/structure_score.py VERSION 3 moved, numbers unchanged; new: the keyed record,
  row_block (never raises), `python -m eval.structure freeze <rs suite> --cache <dir>`.
- eval/structure_records/dev-v2-rs2.json (56 boards, 13 s) and place-v2-rs2.json (35, 4 s), frozen once from the
  suites' own boards (rs_cases, sha256-checked) and KiCad 9.0.8 resaves of the designers' boards
  (runs/referee/pcb-nc4l/designer_k9). Key = sha256 of the board's input.layout.json: 91 distinct keys (rs and rs2
  layout files are the same bytes).
- metrics.tiers: detail.structure after detail.layout; EVALUATOR "e11". run_suite and e2e DETAIL_KEYS += "structure".
- No new suite (the lead's guard 1): rs2 suites, rs_cases.OVERLAY and e2e.CARRY_EXTS unchanged. The plan's rs3 form
  was dropped: the record is found by its layout file's hash, and that file already sits beside every scored board.
- Pins: eval/tests/test_p1_release.py E11_FILES (6) + E11_READER_FILES (e2e.py); eval/tests/test_structure.py (31
  tests, ported from the tool's 26 + keyed record + frozen records + "nothing reads the block").

## Checks
| check | result |
|---|---|
| rescore of v34 e10 r1 dev-v2-rs2 + js-v5 e10 r1 place-v2-rs2 (no routing, 88 s, CPUs 0-7,16-23) | 91 of 91 rows: every tier key and every stored detail key equal; 0 skipped |
| detail.structure on those rows | 91 of 91 present, no error, counts false |
| designer numbers vs step 2's tool (runs/referee/pcb-nc4l/e10/) | 91 of 91 equal |
| version numbers vs the tool | 86 of 91 equal; the 5 others all hold copper the scorer deleted (block = legal copper) |
| canaries under e11 | 25 of 25 flagged, 9 controls clean |
| eval/tests + scoreboard/tests (pinned) | see the handoff (tools/q log runs/logs/) |

Rescore detail: runs/referee/pcb-nc4l/s3/rescore_e11.json (script rescore_e11.py beside it).

## e10 runs while e11 is staged
- A confirm run runs from a worktree at e10's release commit 6be720d5 (eval/jobs/aa_runs.py checks its eval/); only
  aa_runs.py itself runs from the main tree, and e11 leaves it alone. The confirm gate (runs/referee/pcb-9f4t/
  make_plan_rep.py) now accepts the e11 stage when aa_runs.py keeps the release commit's bytes.
- Stored-row readers (e10_tables.check_identity, so screen_e10.py): the main tree may fail the e10 guard only by the
  e11 stage (scoreboard/tools/e10_tree_rule.py only_e11_stage, narrow: one more eval/ file refuses). The run's own
  tree must still hold e10's content. Screen control re-run after the edit: 9 of 9 made-up cases as before.

Next: the request for the owner's eval/VERSION bump (comms/rfc/), with eval/PROTOCOL.md sections 14 (e10) and 15
(the structure score; draft runs/referee/pcb-nc4l/s3/protocol_draft.md); ask the owner to bump only after the v37
confirm runs have ended.
