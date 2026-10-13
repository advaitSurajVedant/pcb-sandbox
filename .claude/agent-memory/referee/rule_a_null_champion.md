---
name: rule-a-null-champion
description: Rule A (eval.compare.decide) passes none of the champion's own 3 runs on dev-v2 under e7 (pcb-7yts), and what the request's options A and B read there (pcb-n1bx, 4 of 6 each) - what to write beside an inconclusive, and the tool pairs to copy
metadata:
  type: project
---

Measured 2026-10-11 (report scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md, "measurement, no verdict"): on
dev-v2, condition 2 (not worse) fails for each single v21 e7 run, 3 of 3 against all 3 runs and 3 of 3 against the
other two; the clean share fails on all 6 lines (T2 too on one). dev-v1: 0 and 0, every interval exactly 0. Run c1's
clean-share line equals fr-keepout-v22's published one figure for figure (-.0238, -.0536 to 0, same 3 boards).

**Why:** a board's clean value is the share of its rows that are clean, so against a 3-run bar the 3 flip boards
(cat-trainer, deskbot, hm-mod-rpi-rtc) are fractions. On 56 boards ONE board lower by 1/3 moves the mean by 1/168 =
.00595, more than GATE_EPS .005, and the bootstrap's lower end lands there even when the mean is positive (c2, c3:
18 clean boards, mean +.0119, lower end -.0119).

Options of the lead's request (comms/rfc/2026-10-11-promote-comparison-flipping-boards.md, open; pcb-n1bx closed;
report scoreboard/reports/2026-10-11-rule-a-options-v21-e7.md): condition 2 holds in 0 of 6 dev-v2 null lines as
released, 4 of 6 under A (clean share over boards steady in B's rows) and 4 of 6 under B (lower end against -m,
m = 2.5 x the noise files' se on the clean flag = .0631 = 3.5 boards). The same two fail under both: c1 with one
left out (clean share) and c2 with one left out (T2). v22's rows: no failing condition on dev-v2 under A or B
(informational, not a verdict).

**g1's content step (pcb-sy38 step 1) TRIED AND TAKEN BACK 2026-10-13 05:21, no release** (handoff
comms/handoffs/referee/2026-10-13-pcb-sy38-step1.md; ruling runs/referee/pcb-sy38/ruling-step1.md). With the patch in
the main tree: eval/tests 337 of 337, canary gate 21 of 21 flagged, but scoreboard tests 30 of 488 FAILED (baseline
0): 28 in test_verdict_v23_e7.py (the tool's guard reads the REAL repo: "eval/ has uncommitted changes", true in any
step that edits eval/ until the driver commits), 1 the R7 stop of the section-6 tool (on purpose), 1 in
test_rule_a_null_v21_e7.py that pins e7's condition 2 on a flip board through the live eval.compare. Reverted with
git apply -R; pcb-sy38 stays in progress for the lead's word (my pick: step 1 reads the failed set against the
measured list of 30, step 2 ends with none failed and rules on three guards + that pin). Blob ids with the patch in:
PROTOCOL.md b23c463, compare.py c6d013a, test_compare.py cc90e25, test_p1_release.py 42915d7 (two differ from the
patch's index lines: the base moved; read them from git at the release commit).
**Why it went wrong:** the request promised "the scoreboard tests pass" without ever running them with the patch in,
and before the apply I ruled "exactly one test may fail" from memory of one test. **How to apply:** before a release
request or a ruling names a test condition, search the tools (`rg -l "uncommitted changes|import compare"
scoreboard/tools scoreboard/tests`) and say which tests read the live tree; a test that calls a tool's tree guard on
made-up rows is not independent of the tree. A strict ruling written before the apply made the outcome mechanical
(revert, 2 calls); keep that. A content step = about 14 calls when nothing is ruled; this one took 46 (cap 45).

**Release request for letter A: FILED 2026-10-11** (pcb-8flp closed; comms/rfc/2026-10-11-promote-comparison-release.md,
open, one yes or no; lead task pcb-fyr6). Name g1 beside e7, a RELEASES line, VERSION untouched. Material in
runs/referee/compare-A/: make_patch.py --tests (scratch worktree tree/, edits as exact string replacements from
`git show HEAD:<path>`, patch sha256 c8a6f506..., 4 files, a mutant with one line put back), run.py [--mutant] (the
patched module loaded from the scratch copy by importlib, on stored rows: column A 18 of 18, nothing else changed 18
of 18, one-run bar 12 of 12), build_request.py [--check] (request from a template with placeholders; the diff inside
it must hash to the patch). With the patch v22's stored dev-v2 rows read promote (informational; a verdict is the
lead's separate task). After a yes, only when no hidden-test job is live: step 1 = sha256, git apply, all eval tests,
canary gate, scoreboard tests; step 2 = the g1 line, the null run published from the main tree, and the scoreboard
tools' ALLOWED_EVAL_DIFF gets the four files by blob id.

**How to apply:**
- When a rule A verdict on dev-v2 reads inconclusive by condition 2's clean share, write beside it that the
  champion's own runs read the same (cite the report). It is a fact about the comparison, not about the candidate.
  Do not change or re-read the rule myself: a change is an evaluator release by request, and the lead decides
  whether to ask. See [[fix-version-verdict]].
- After a champion or bar change, repeat the null check before reading a rule A verdict: copy
  scoreboard/tools/rule_a_null_v21_e7.py (steps rules, run; control = the last published verdict out of the tool's
  own path) and runs/referee/rule-a-null/verify.py (raw rows, no eval.compare, --selftest). About 35 tool calls.
- If the human accepts A or B: my release request starts from scoreboard/tools/rule_a_options_v21_e7.py (rules,
  run, note; formulas O4, O5 in its READING) and runs/referee/rule-a-options/verify.py (701 checks); acceptance =
  the null run and the two controls again.
- A "steady in B's rows" rule depends on how many runs the bar has: over 2 runs a 3-run flip board can look steady
  (c1 with one left out fails option A on cat-trainer). Say per line which boards were left out.
- A made-worse control built on a run that already sits below the bar (c1: none of the 3 flip boards clean) cannot
  show how loose a margin rule is. Ask for, or name as not run, a control level with the bar.
- Do not predict a bootstrap lower end from the mean or from clean counts: my guess (only the run with fewer clean
  boards fails) was wrong. Write the reading first, then run.
- Condition 2 has two parts (T2, clean share); T3 is not in it (eval/compare.py 170-171, PROTOCOL.md 164).
- A note with a line cap for another role's file: generate it, refuse to append above the cap, put an unbreakable
  path last in its sentence (it cost a wrapped line twice), append once by the script, and check with git diff
  that only lines were added.
- JSON peeks in a bead that forbids inline python: `jq -c '<filter>' file` as one plain command.
- Any eval/ code edit drags eval/tests/test_p1_release.py along: it pins every eval/ file outside the placement set by
  git blob id, so the patch generator computes the new ids and writes them into that test (G1_FILES beside E7_FILES).
- Before writing "runs keep their label" in a release beside the evaluator: eval/baselines/publish.status compares the
  run's eval_commit tree with the release commit's. After such a release a run from the main tree reads
  informational; runs that count come from the release tree (stored e7 runs carry fdd5eef). Say so in the request.
- A request built from a template with placeholders (counts from the result files, fixed claims asserted) needs no
  sentence-by-sentence recount; keep the checker's "no code words" regex off plain words (decide( not decide).
