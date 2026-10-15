title: Score the hidden test by the clean rule (each hidden board gets its own rule set, as the suites do)
author: referee (task pcb-981x, Step C pre-check; asked by the lead, PLAN c20261015-110817)
status: accepted: A (the human's answer in STATUS.md, 2026-10-15 15:20, commit 6606c15c; no A2; lead, PLAN c20261015-162940)

In short: this is about the hidden test, the boards no agent sees, which decide whether a router version may
replace the champion. Since 2026-10-15 every board we measure on is scored by the clean rule you approved: each
board gets its own rule set (a common fab's limits, tightened where the designer's own file is stricter), and the
designer's own errors on the unrouted board do not count against the router. The hidden-test runner was never
given that step: it scores each hidden board on the rules stored in the board file, with the designer's own errors
counted. It comes up now because router version 25 may soon need the hidden test (its two confirmation runs started
today, 11:26, about 2.5 hours), and only 1 of this month's 4 hidden-test runs is left.
The question: before that run, should the hidden-test runner build each hidden board's rule set the way the suites
get theirs?
- A, fix first (my pick): the runner gives each hidden board its rule set and its list of designer errors with the
  same code the suites used, and asks the router for every connection of every net (the suites ask only for the
  connections the designer actually made, which needs the designer's routed board; hidden folders don't have it).
  Gains: the answer measures what the suites measure, so a version that wins on the suites is judged by the same
  rule. Costs: one change to the runner, a short check on the dev pool and one release approval from you (a
  hidden-test-only release, like the two earlier ones; suite scores don't move), about one Referee step; preparing
  the boards adds roughly 10 to 25 minutes to the run.
- B, run it as it stands: no change. Costs: the answer reads a different rule (the board files' own rules, the
  designer's errors counted, zones not refilled); a version tuned to the rule sets could read "worse" or "not worse"
  for reasons the suites never show.
- A2, A with your designer boards: if you put each hidden board's designer routed board in its folder (you wrote on
  2026-10-14 that they might be added), the runner asks for exactly the designer's connections, like the suites.
Separately, so you know: your hidden-test tool answers "not worse" from mean completion (within 0.005) and the
count of integrity or short failures; it never counts clean boards, while program.md's promotion rule says "no fewer
clean boards". Only you can change that tool. If you want, I write the small change for you to apply; A works
either way.
If you don't answer: the lead keeps v25's hidden test on hold until you do (the run is the month's last); nothing
else waits on it.

problem: eval/holdout.py (blob of 36bcfe22) prepares a hidden board in prepare() (eval/holdout.py:134-150): copy
unrouted.kicad_pcb, resave twice with pcbnew 9.0.8, keep input.kicad_pcb + input.kicad_pro. It writes no
input.kicad_dru, input.rules.json, input.designer.json or input.required.json. eval/metrics.designer_of returns None
for a board without input.designer.json (eval/metrics.py:201-212), so tiers() takes the e8 branch: DRC on the board
file's own project rules (eval/metrics.py:597, rules_from=inp), e8 width limits from that project file
(eval/metrics.py:601-605), no zone refill (eval/metrics.py:593-594 only for rule-set boards), the designer's own
errors counted in T3 (metrics docstring lines 9-17: "A board without a designer list is scored as under e8"). The
lead's read is confirmed. Also: width_form() (eval/holdout.py:198-208) requires track_width_limit "1B" on every
scored row and would stop a fixed run with exit 6 (rule-set rows read "rule set"); tools/holdout decides on
mean_t2 +-0.005 and t0t1 only (tools/holdout:12-18, 205), not on clean counts (program.md line 112-113).

What the hidden case holds (tools/holdout:4-10, eval/holdout.py:4): unrouted.kicad_pcb (KiCad 5 or older),
unrouted.dsn, metadata.normalized.json. Which eval/rulesets.py functions would build the rule-set files from that:
- rulesets.designer_sets(raw) (eval/rulesets.py:241-256): the designer's own rule keys from a KiCad 4/5 file's setup.
  On the hidden case: the hidden unrouted.kicad_pcb itself. Dev-pool check (informational,
  runs/referee/pcb-981x/stepc_devpool_check.py, stepc_devpool.json): for all 91 suite boards, designer_sets of the
  pool's unrouted.kicad_pcb equals designer_sets of the fetched routed raw.kicad_pcb (91 of 91 the same).
- rulesets.make(input_pcb, input_pro, own_keys) (eval/rulesets.py:315): project rules + .kicad_dru + record from the
  prepared input and its pads. No designer board needed.
- rulesets.designer_list(reference_pcb, rules_dir) (eval/rulesets.py:447-488): the designer's own errors, from the
  placed, unrouted board refilled under the rule set (both suites used the designer's placed board without
  tracks). On the hidden case: the prepared input itself. No routed board needed.
- connectivity.write_list / designer_list (eval/connectivity.py:270-286): NEEDS the designer's routed board
  (runs/fixtures/<id>/raw.kicad_pcb; fetching is never allowed for hidden boards). Without it the fix needs one new
  form: a required list from the board's own nets (each net's pads one group, the e8 count pads minus 1), in the
  input.required.json shape. On the suites, 11 of 91 boards (6 small, 4 medium, 1 large) have a designer list that
  differs from that (joins the designer left open, ambiguous pads; dev-v2 9062 designer joins vs 9135 net joins,
  place-v2 4078 vs 4095). Both sides of the hidden test meet the same list, so the comparison stays paired.
- layout.write_designer: needs the routed board; not needed (layout_of returns None without the file,
  eval/layout.py:244-252; layout is reported, not decided on).

proposal (A): in eval/holdout.py only, after prepare(): (1) own = rulesets.designer_sets(src/unrouted.kicad_pcb);
pro, dru, rec = rulesets.make(input, input.kicad_pro, own); write input.kicad_pro (replaced), input.kicad_dru,
input.rules.json; (2) input.designer.json = rulesets.designer_list(<copy of the prepared input>, board dir); (3)
input.required.json from the board's own nets (new helper in eval/holdout.py, same keys as connectivity.required_of
expects: groups, counts); (4) width_form(): a scored row is ok when track_width_limit is "rule set" and neck_check
is false (form "e9"); (5) the summary line adds each side's clean count (display only). A board whose rule-set step
fails scores as an error for both sides, as a preparation failure does now. eval/metrics.py, rulesets.py,
connectivity.py and every suite file unchanged. Released as a hidden-test-only release (h3) beside e9, with the
tree guard's content updated for the one file, tests in eval/tests/test_holdout*.py, then tools/holdout plumbing on
3 dev-pool boards before the decision run.
A2 adds: if <board>/raw.kicad_pcb exists, the required list comes from connectivity.designer_list(raw, input)
exactly as on the suites.

expected effect: hidden boards scored by the clean rule; suite scores and the scorer unchanged; preparation adds an
estimated 10-25 min for about 209 boards (designer list DRC + refill, 4 at a time; the largest suite board took
146 s). Risk: a hidden board in a form the rule-set code never met (scored as an error for both sides; the summary
counts them).

verify: eval tests green; the e9 suite rule sets rebuilt by the same calls on dev-v2 boards give the same .kicad_pro
and .kicad_dru bytes (except the required list form); tools/holdout plumbing answers yes/no with width form e9 on
3 dev-pool boards.

rollback: drop the h3 line; eval/holdout.py back to blob 36bcfe22.
