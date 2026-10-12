---
name: place-v2-version-runs
description: pcb-jy5i CLOSED 2026-10-12 — placement-v4 on place-v2 under e7: 3 runs + line_gain YES against the grid bar (rules 1, 2, 3); the guard reading "a NEW T0/T1 failure" formed the word and is the lead's to overrule (old place tool: NO); the verdict tool to copy, the run recipe (12 waves of 3), the main-tree ruling, and why a gpu-run launch order means foreground waves
metadata:
  type: project
---

pcb-jy5i scored placement-v4 (c28ee7c) on place-v2 under e7 / p1: 3 complete runs, one per step, then the line_gain
verdict against the grid bar in a 4th step. Follows [[place-v2-floor-bar]] and [[place-v2-grid-runs]]. CLOSED
2026-10-12 (handoff comms/handoffs/referee/2026-10-12-pcb-jy5i-step4.md).

**Verdict (scoreboard/reports/2026-10-12-placement-v4-vs-grid-place-v2-e7.json and .md):** line_gain YES by rules 1,
2 and 3: mean T2 .598462 -> .917992 (+.319530 against .01); 11 boards newly clean, 0 lost; 17 boards up by .10 or
more, 0 beyond the fall bound. P0 35 of 35 in each run; mean T2 per run .917742, .917593, .918641; clean 16, 15, 14
(3 of 3 on 14 boards). Own floor .005 (SE .001814), ratio 1.0 to the champion's. Noisy boards 12 of 35. Over the 25
boards the grid places: +.072245, rule 1 still holds. No promotion; champions.json untouched; no hidden-test call.
The noise file scoreboard/noise/e7-place-v2.json now has a line_best block (placement-v4's 3 runs, rows_sha256).

**The guard reading, OPEN for the lead (check the next REVIEW before any later verdict on this suite):**
placement-v4 has 1 short on NavigationThing in each run; the grid bar has 3 there in each run. program.md: "A new T0
or T1 failure is never a gain." I formed the word with that wording (new = the bar does not fail the same tier on
that board in EVERY one of its runs): guard holds, YES. The place-v1 tool's guard (gain_place_p1.fails: any P0, T0 or
T1 on a candidate row) gives NO; the report carries both words and a "FOR THE LEAD TO OVERRULE" line.
**Why:** program.md is the rule; the dev-suite tools already read it so (scoreboard/tools/verdict_rerun.py new_T1).
**How to apply:** when a step says "definitions unchanged" and a copied definition is stricter or looser than
program.md in a way that decides the word, form the word by program.md, print the other word beside it, and say in
RULES that I knew of the difference before the hash. A later version compared with placement-v4 on place-v2 meets
the same board: a short on NavigationThing is "not new" against placement-v4 too.

**Tool to copy:** scoreboard/tools/gain_place_v2_e7.py (`--rules` once after the head is written by hand, then write,
then `--check`; exit 2 = a stop condition, exit 1 = a stored file differs). It loads gain_place_p1.py and
noise_place_p1.py as private modules (a test compares the definitions' source), reads rows only after the head's
sha256 is recorded in runs/referee/placement-v4-place-v2/verdict_rules.json, and writes only the noise file's
line_best keys (noise_place_v2_e7.py keeps them on a re-publish; order after a grid change: noise tool, verdict
tool, both --check). For a version against the line's best (not the grid): copy gain_placement_v5_e7.py and take
read_rows, waves_problems, own_floor and new_failures from this tool. A wave counts on same_eval_tree_as_release OR
tree_rule_ok ([[h2-record-tree-rule]]).

**How a run goes (about 12 calls for the waves, 42 min; a repeat step about 25 calls):**
1. First call `uv run python scoreboard/tools/place_v2_tree_rule.py` (ok true), then
   `runs/referee/placement-v4-place-v2/step.json` = step N + the `date` of the first call; `rec.py check RUN` prints
   the 12 wave lists (plan_same must be true). Guards and any ruling go on the bead BEFORE wave 1.
2. One wave per call (timeout 600000): `rec.py pre RUN N && uv run python -m eval.place_suite RUN --source placer
   --commit c28ee7c --cmd "<placement-v4's command: --budget-s 300 --channel 1 --spread 2>" --manifest
   eval/suites/place-v2.json --jobs 4 --cpus 0-7,16-23 --boards <wave> > rN-wK.out 2>&1 && rec.py post RUN N`;
   wave 12's call also runs place_suite with no --boards, `post RUN summary`, `rec.py waves RUN`.
3. Add the run to CFG["runs"] in scoreboard/tools/place_v2_version_run.py; `... N` then `... N --check`, and
   `--check` of the earlier runs (an edit must move nothing in them).
4. bd note in its own call (`bd note <id> --file <note.md>`); the bead stays open until the verdict step.

**The main tree's router/ moved (run 3): my ruling, upheld by the lead (REVIEW c20261012-095417), for the next
version's runs too.** The builder edits router/place for the next version in the same cycle, so `git diff a4ed702
HEAD -- router` prints files. A place_suite run does not execute the main tree's router/: no module under eval/
imports router (the 4 router files in runs/referee/h2-record/closure.json come from command strings), the placer
runs in eval.e2e.tree(<commit>) and the inner router in the pin's archive tree. The run counts from the main tree
when the tree rule holds at every pre check, the placer's archive tree equals the commit blob for blob (rec.py) and
`runs/referee/placement-v4-place-v2/placed_sha.py RUN_A RUN_B` (hashes placed.kicad_pcb only, reads no row) reads 35
of 35 equal to an earlier run BEFORE any score is read. A first run of a NEW version has no earlier run to equal:
then the first two conditions carry it, or a worktree; say which on the bead.

**An order "launch through tools/gpu-run" for a place suite = foreground waves** (pcb-u85u, closed: the lead's own
decision, for place-v2 too; upheld again): no job script can start eval.place_suite and cpu_wrap.py is never an
entry point. Say it on the bead before wave 1 as "for the lead to overrule", with "no job id exists".

Lessons:
- Rules before rows means no row on my screen either: never print a run report's "rows" key or a rows.jsonl line
  before the hash; pick scalar keys by name in jq. One such print (5 boards of run 3) had to be disclosed in RULES.
- What I already know before the hash (per-run means from the run reports, the bar's shorts) goes into RULES under
  "What I knew"; a rule I can already see the answer of is still written with its threshold from the bead.
- Bash refuses shell variables (`R=...; $R/x`): whole paths only.
- rec.py here loads the grid recorder as a module and overrides names (HERE, RUNS, waves, tree_checks, record):
  40 lines of change instead of a 350-line copy. A new run id (-r2b) goes into RUNS only (plan.json ignores it).
- Waves of 3 do not bound one board's worst case (300 + 300 s in any wave size). Each worker has its own physical
  cores (place_suite.cpu_groups), so wave size changes no board's cores.
- This bead's LOADED limit was 20 (not pcb-t27j's 21.4) and a gap sample counts only within 60 s of the wave's end.
- Take times from `date` or a stamp, never from memory of the last call.
- A backslash inside an f-string expression fails under Python 3.11: compute the value on its own line.
- Cost: a run step about 25 to 60 calls (the overrun was decisions and tool edits, not the waves); the verdict step
  about 40 calls and 3.9 dollars. When a step's order cannot be carried out as worded, settle it in at most 5 calls
  from memory and the closed decision, then run.
- Do not run pytest in the same message as a wave; do not pipe tools/q through `tail` (it hides the exit line).
