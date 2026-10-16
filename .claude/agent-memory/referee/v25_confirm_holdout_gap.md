---
name: v25-confirm-holdout-gap
description: pcb-981x — v25 e9 confirm DONE (line_gain YES, 35 vs 32); h3 recorded; hidden run launched 10-15 18:26, answer pending; clean counts need the human (RFC pcb-qbfk)
metadata:
  type: project
---
pcb-981x Step B DONE 10-15 (c20261015-141229): v25 line_gain YES vs v21 (every-run clean 35 vs 32, lost 0, T2 +.0059);
report scoreboard/reports/e9-dev-v25-confirm.md/.json; verdict tool runs/referee/pcb-981x/verdict_b.py (reusable shape:
A = clean in every candidate run, B = champion's single run, lost = B - A strict). Flips: cat-trainer, deskbot.
Place run 2 job e9-place-2-20261015-142911 @7b1df7f2. NEXT: handoff 2026-10-15-pcb-981x-stepB.md "Next".
Lesson: aa_runs.py rows sit in the WORKTREE until each run ends (empty runs/eval/<id> is not a failure).

Hidden-test gap (Step C pre-check, confirmed by code): eval/holdout.py prepare() builds no e9 rule set →
metrics takes the e8 branch on hidden boards. width_form() demands limit "1B" (a rule-set fix must change it).
tools/holdout (human-owned) answers on mean_t2 ±0.005 and t0t1 only — never clean counts, though program.md's
promotion rule says "no fewer clean boards". connectivity.write_list needs the designer's ROUTED board (not in
hidden folders, never fetchable) → hidden required list must come from the board's own nets (11/91 suite boards
differ). designer_sets(unrouted) == designer_sets(raw) on 91/91 dev-pool boards.
h3 (human answered A 15:20): part 1 STAGED 10-15 (c20261015-162940) in runs/referee/pcb-981x/h3/ (holdout.py 8ffa7a07,
test_holdout.py f1ecea08; wt_test.py = scratch worktree test, 54 pass; devpool_rs.py 56/56 same rule sets). NEXT =
handoff 2026-10-15-pcb-981x-h3-part1-staged.md "Next". Traps: eval/holdout_place.py reuses holdout.width_form (keep
its default form C); test_p1_release pins holdout.py + test_holdout.py blobs; e9_tree_rule fails any h3 tree until it
gets an h3 list; KiCad 5 pads get fresh uuids at every load (compare designer errors by type+desc, not uuid);
heredocs with braces+quotes get refused -> write a patch script file; place run 3 not done = no eval/ edit yet.
h3 part 2 10-15 (c20261015-173220): plumbing PASSED (yes 3 boards, form e9 6/6), RELEASES h3 line 643ddba0/6606c15c
added; launch REFUSED (exit 65: uncommitted RELEASES) -> NEXT = handoff 2026-10-15-pcb-981x-h3-part2.md "Next" (lead's
ruling on unreadable clean counts, then bare launch, then pcb-u99l v6 screen table with a new screen tool).
10-15 c20261015-180457: hidden run LAUNCHED 18:26 = promote-fr-keepout-v25-20261015-182655 (209 boards, HEAD 0c23b5ed).
Lead's rule: promote only on tools/holdout yes AND v25 hidden clean >= v21's (human reads out.log; RFC pcb-qbfk asks
tools/holdout to print it). NEXT = handoff 2026-10-15-pcb-981x-holdout-launched.md "next" (poll bare, record half).
Trap: `tools/holdout --status` inside a pipe reads "this month 0 of 4" (sandbox can't read the state) — bare only.
**Why:** v25's hidden test (October's last run) waits on h3 being moved into eval/ and recorded.
**How to apply:** never run v25's hidden test before the answer; a hidden-only fix is named hN (h3), and a request
must not write "eval/VERSION" with an eN (tools/pcb reads the highest eN as a release).
