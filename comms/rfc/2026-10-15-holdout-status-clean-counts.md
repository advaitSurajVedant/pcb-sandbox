title: Let the hidden test's status show each side's clean-board count
author: referee
status: accepted

In short: the hidden test that decides whether the better router (v25) replaces the champion (v21) started today
at 18:26 and should finish in about 3 hours. The promotion rule in program.md needs two facts from it: no more
failed or shorted boards than the champion (the tool's yes/no covers that) and no fewer clean boards than the champion
(the tool never shows that to the Referee). The lead has asked you to read the two clean counts from the finished
run's log by hand. This request asks whether the hidden-test tool should print them itself.
The question: should `tools/holdout --status <run>` print one extra line with each side's clean-board count?
- A (my pick): yes, one display line, for a run named on the command line. It reads the summary line that the
  hidden-test script already writes into the run's kept log, so it works for today's run too, after the fact. Gain:
  no hand reading for this or any later promotion; the Referee can record both halves of the rule. Cost: the Referee
  sees two whole numbers per run (how many hidden boards each side made clean), never which boards; at 4 runs a month
  that tells us almost nothing we could tune on. About 12 lines in the tool's status code; the yes/no is unchanged.
- B: make the tool's "not worse" answer itself require no fewer clean boards (as program.md says), so nobody needs
  to read numbers. Gain: nothing extra is shown. Cost: it changes how the tool answers, it would not apply to
  today's run (that answer is written when the run ends, by today's rule), so you would still read today's counts.
- C: no change; you read the counts from the log after each promotion run.
If you don't answer: nothing changes; today's run waits for your hand reading before any promotion (the lead's
ruling), and v21 stays champion until then.

problem:
- program.md, Plateau and pivot rules, Promotion: "the hidden test's 'not worse' (no fewer clean boards than the
  champion, no more T0 or T1 failures)". The lead's rule for v25 (task pcb-981x, REVIEW c20261015-173220): tools/holdout
  yes AND v25's hidden clean count >= v21's.
- tools/holdout answers yes/no on mean T2 within 0.005 and the per-side count of boards with an integrity failure or
  a short (lines 205-206). For a real run, `--status <id>` prints only that answer and the width-form line (show(),
  lines 37-57); the verdict and output lines are printed for plumbing only (line 51).
- eval/holdout.py (release h3, recorded at 643ddba0) already prints, as the line before the verdict line, a summary
  line whose "candidate" and "reference" parts hold "clean" (boards whose every row is clean, clean_count()),
  "T0_failures" and "total_T1" (eval/holdout.py lines 237-254, 370-375). That line stays in the run's out.log, kept
  after the run, but no command the Referee may run shows it.
- Second, smaller: the width-form line reads the e8 key "limit_1B" (tools/holdout line 192); h3's summary names it
  "limit_rule_set" (eval/holdout.py line 274), so the line reads "width form not stated" on every h3 run (display only;
  eval/holdout.py itself exits 6 on a wrong form, seen in plumbing job holdout-plumbing-h3-plumbing-v25-20261015-175336).

proposal (option A; tools/holdout is yours, so this is the exact diff for you to apply):
1. In show(), after line 50 (the width-form line), add:

```bash
  if [[ "${2:-}" == full && ( "$a" == yes || "$a" == no ) ]]; then   # program.md Promotion: both sides' clean counts
    own "$d/out.log" 2> /dev/null | python3 -c '
import json, sys
ls = [x for x in sys.stdin.read().splitlines() if x.strip()]
try:
    s, v = json.loads(ls[-2]), json.loads(ls[-1])
    c, r = s["candidate"], s["reference"]
    print("[holdout] clean boards: candidate %d, reference %d; T0/T1 failures: candidate %d, reference %d" % (
        c["clean"], r["clean"], v["candidate"]["t0t1"], v["reference"]["t0t1"]))
except (IndexError, ValueError, KeyError, TypeError):
    print("[holdout] clean boards: not stated")' || true
  fi
```

2. Line 192, read either key:

```diff
-    form = (f"{w['form']}: {w['limit_1B']} of {w['scored']} scored rows held to the board's own widths, "
+    held = w["limit_1B"] if "limit_1B" in w else w["limit_rule_set"]
+    form = (f"{w['form']}: {held} of {w['scored']} scored rows held to the form's width limit, "
```

Change 2 is written when a run ends, so today's run keeps "not stated"; change 1 reads the kept log, so it shows
today's counts once the run has answered. Placement runs (eval/holdout_place.py, h2) print a different summary line:
their status reads "clean boards: not stated", as before.

expected effect: on tiers none (display only; the yes/no rule and the scripts are unchanged). On risk: two integers
per finished run reach the Referee's context. On tokens: one line per status call.

verify:
- Done before filing: the block, word for word, on made-up logs (runs/referee/pcb-981x/rfc_status_check.sh): a
  finished run prints both counts; list mode and a running job print nothing; an h2-style summary and a missing log
  print "not stated".
- `tools/holdout --status holdout-plumbing-h3-plumbing-v25-20261015-175336` prints
  "clean boards: candidate 3, reference 3; T0/T1 failures: candidate 0, reference 0" (that practice run, 3 dev boards:
  both sides clean on 3 of 3, per its summary line).
- `tools/holdout --status promote-fr-keepout-v25-20261015-182655`, once answered, prints the line; the Referee records
  both halves in scoreboard/reports/ and the lead decides the promotion.
- bare `tools/holdout --status` (the list) is unchanged.

rollback: remove the added block and restore line 192.
decision: accepted by the human on 2026-10-16
