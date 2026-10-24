# E066 step 3: make Horticulture score clean in the stored runs (final gate for E066)

Context (`python3 tools/lab.py exp show E066`): step 2 built router/bundle_finish/ (blocked, lay, shift, finish) and
closed Horticulture's single open in stored Router v40 runs 1 and 2 (shift 0.25 mm), not in run 3 (the only free
shift, 0.5 mm, added clearance errors, shorts and mask bridges). ExG, pwm-2420 and NunchukRF are out of scope.
Catch: the Referee's rows (scoreboard/noise/e11-dev-v2-rs2.json, board pcbench__Horticulture_...) show T3 (counted
DRC errors) = 1, 1, 0 for runs 1, 2, 3. So runs 1 and 2 may still be unclean after the open is closed, and run 3, the
only one with no counted error, is the one the finisher failed. Clean = T0 true, T1 0, T2 1.0, T3 0.

Inputs: runs/builder/e066/ (step 2 outputs and moves.jsonl), scripts/e066_run.py, router/bundle_finish/,
stored boards runs/eval/fr-keepout@v40-e11-r{1,2,3}/dev-v2-rs2/<Horticulture board>/. Run with /usr/bin/python3.

PART 1 (first, at most 8 calls): score step 2's finished Horticulture boards for runs 1 and 2 with the frozen scorer
(playbook score-board-pair-10). Before scoring, copy the input's .kicad_pro, .kicad_dru and .necks.json next to the
routed file as routed.* (else T0 reads false). Print T0, T1, T2, T3, clean, counted error types. If T3 is still 1,
say what the error is, where, and whether it comes from the finisher or was in v40's board already.
PART 2: graded shift for run 3: try shift sizes 0.05 to 0.5 mm in 0.05 steps on both sides, smallest first, or move
only the wires of the bundle that block; keep a move only if the scorer's counted shorts (T1) and errors (T3) do not
rise and the open count drops. Score run 3's output the same way.
PART 3 (only if PART 1 found a counted error the finisher can remove in at most 10 calls, e.g. a stub at the open's
end): remove it and re-score. Otherwise skip.

Done when: a table for Horticulture runs 1-3 (opens before -> after, T1, T3, clean by the scorer, seconds used vs
about 330 s left), moves.jsonl appended, the no-op check on a clean board still byte-identical, and the handoff states
the gate's answer. All numbers informational.

Gate (pre-ruled, final for E066): Horticulture scores clean in at least 2 of the 3 stored runs within its time left
-> the next step wires the finisher after Router v40 and registers a version. Fewer -> the lead stops E066.

Budget: this one step, at most 45 tool calls. Foreground only: no Freerouting run, no gpu-run, no background Bash, no
sleep or poll loops. If one board needs over 5 min of wall, stop it and report.
