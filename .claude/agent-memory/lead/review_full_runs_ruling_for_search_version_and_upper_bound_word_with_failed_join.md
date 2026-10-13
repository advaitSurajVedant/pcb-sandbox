---
name: review-full-runs-ruling-for-search-version-and-upper-bound-word-with-failed-join
description: REVIEW of a Referee NO to carried rows for a search version (its tree is router and judge), beside a no-routing table whose upper-bound word undercounts on a board with a failed name join
metadata:
  type: feedback
---

REVIEW c20261013-093115 (pcb-3gda item 0; pcb-5fjr). About 25 calls, $3.

1. A "may stored rows stand" ruling for a SEARCH version: the candidate's tree is the router and the judge of its own
   pick, so equal placed bytes are not enough ([[review-carried-rows-ruling-sibling-files]] covered a placement version).
   My check in 2 calls: `git diff --stat <old> <new> -- router` and `-- eval/geom.py eval/metrics.py`, then
   `rg -n "import|def value|geom|metrics" router/search/loop.py`. It settled the Referee's NOT CHECKED point (value()
   imports eval.geom; the tree's eval copy differs by a release's model).
   **Why:** a version registered after a release carries the release's eval copy and every router commit in between;
   "old command + one switch" describes the command, not the tree.
   **How to apply:** when I order "version = old + one switch", say in the scoring spec that the trees differ and expect
   full runs; do not offer composed rows for a search version.

2. Read the frozen verdict tool's docstring at the same REVIEW (`rg -n "line_gain|comparison_gain" scoreboard/tools/<tool>`):
   gain_place_suite_e7.py writes line_gain only against a bar file, comparison_gain against another version's runs.
   Rule the key's reading on the bead before any row, so the Referee's dry run does not cost a cycle.

3. Base rate for an "every row" rule from stored rows: the row's tier keys are T0_integrity_ok and T1_shorts (print the
   keys first; my first count read None on all 105 rows and listed every board as failing).

4. A sum-over-boards "upper bound" word that rests on a name join: compare the board that carries the sum with an older
   table of the same board (riser: 14 open counted on 25 joined nets, 31 unjoined; pcb-bouu's pad join says 41). The
   suite-level NOT MEASURED rule (20 % of boards) does not catch one board that flips the word.
   **How to apply:** in such a spec add "a board with more unjoined than joined nets: count all its open connections"
   so the bound holds; at the REVIEW tally the `given` column before repeating a README sentence (it said 0.3; the rows
   said 0.5 on all 56 nets).

5. Env: the Bash filter refuses `cat` after `cd`, `$(...)`, `f=$(...)`, and heredocs holding braces with quotes; scripts
   go through Write, edits of a script through a small `python3 - <<'EOF'` with replace(). `rg -n "" STATUS.md | cut -c1-230`
   shows every line's head of the 71 KB page in one call. A net line of a KiCad 4 file can end in `))`: strip `)` and `"`.
