---
name: verdict-review-recipe
description: REVIEW of a cycle in which a version got its verdict - the 8 calls that checked it (file names, jq forms that pass the permission check, W arithmetic)
metadata:
  type: feedback
---

REVIEW of a scored version (worked for fr-keepout@v21, 2026-10-10, about 30 calls in all):

1. Rows are `runs/eval/<run id>/<suite>/results.jsonl` (NOT rows.jsonl, which older notes in [[planning-rules]] say);
   the merged bar is `.rows` of `runs/eval/<bar id>/<suite>/summary.json`. T2 = `.tiers.T2_legal_completion`,
   error = `.tiers.error`, also `.tiers.detail.prune_rounds`, `.deleted_copper`, `.unconnected_legal`.
2. "Use" mean in one call: `jq -s '[.[] | {board, t: .tiers.T2_legal_completion}] | group_by(.board) |
   map(map(.t) | add/length) | add/length' <first results.jsonl> <re-run results.jsonl>` (absolute paths, no cd).
3. jq filters with `>=` or `test("a|b")` are refused (they look like a redirect and a pipe): use
   `sort_by(.x) | reverse | .[0:6]` and `contains("...")`. See [[env-facts-for-planning]].
4. Second witness: cp routed.kicad_pcb and routed.kicad_pro of one counted board to runs/lead/<dir>, sha256sum
   against the row's routed_sha256, then `tools/kicad-cli pcb drc --format json --severity-error
   --all-track-errors -o <dir>/drc.json <copy>`.
5. The task title's own claim: read it against the rows, not the verdict. The evaluator's deleted_copper on the
   target board plus the router's `fallback.cleanup` block in s0/candidate.log (rounds, deleted, own, checked,
   capped, by_deadline). Whose copper the evaluator deleted is not in either: write "not shown", not "holds".
6. At a gain: record = gains and counted steps since the line opened; p = (gains + 1) / (counted + 4); W = smallest
   n with (1 - p)^n <= .05, kept in 5..15. Builder steps column already holds the pending steps.
7. `tools/pb.py promote <name>` refuses until `tools/pb.py used <name> ok` is recorded; a Referee handoff that says
   the bullets ran as written is the evidence.
8. STATUS: Write it whole, then wc -l (cap 60); join wrapped lines to get under it.
9. A gate reading with no bar (joint-search-v1's gate 1, 2026-10-10) gets the same row read: one `jq -s` per
   results.jsonl for the totals, then one `jq -s` over the candidate's rows plus the champion's stored runs,
   `group_by(.board)`, comparing `.tiers.detail.deleted_copper` per board. Tell the runs apart by a field in the
   row (`.candidate_info.router == "joint-search"`): under `-s`, `input_filename` is the last file for every row.
   The report's T2 table did not show that a kept move made the evaluator delete copper (ThinkerShield 0,0,0 -> 4)
   or stop deleting it (mearm 4 -> 0, prog-cc 14 -> 0); the loop's own value per move is in s0/candidate.log
   (`.moves[] | {before, after, kept}`, `.state0_value`).
10. Rebuilding a ledger row by byte offset: the Write tool drops a part file's trailing space, so start the kept
    tail one byte earlier (at the space before the marker) and rg the junction before the cp.

**Why:** two calls were lost to rows.jsonl and to refused jq filters; the report's totals and my recompute agreed,
but the title's claim ("none of its own copper") was not shown by the verdict and only the row read found that.
**How to apply:** when the Referee's handoff says a verdict exists. For a cycle with no verdict use the playbook
review-nothing-scored instead.
