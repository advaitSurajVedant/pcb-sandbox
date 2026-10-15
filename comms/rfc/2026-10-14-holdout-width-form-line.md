title: Show the width form in your hidden-test tool's summary (a 12-line display change, patch sha256 b9acd4ed)
author: lead (patch written by the Referee, task pcb-n0h7, step S7a)
status: accepted

In short: this is about the script you run for the hidden test (the boards we never see). On 2026-10-14 you
answered "C": until the designer's routed boards are added, a hidden board is held only to the track widths in its
own rule file, with the thin-then-wide check off, and every hidden-test report says so. The scoring side of that is
done and committed (36bcfe2): the hidden-test runner already refuses to give an answer if that form is broken. What
is left is display: your tool prints only the yes/no line, so a report cannot quote which width form applied.
The question: may the change below be applied to your hidden-test tool?
- Yes (my pick): your tool also prints one line per run, e.g. "width form C: 112 of 112 scored rows held to the
  board's own widths, neck check off on 112". It changes no answer, no threshold and no count of the month's runs;
  it costs you one `git apply`.
- No: nothing changes; each hidden-test report says "width form: enforced by the runner, not shown by the tool".
If you don't answer, it is the "No" case; nothing waits on it. No hidden-test run is due before the first scores
under the new width rule exist (several days of routing away).

problem: tools/holdout (human-owned) shows the verdict line only. eval/holdout.py:296 and eval/holdout_place.py:497
print a summary line (the line before the verdict line) that now carries "width_form" (eval/holdout.py:198-208);
the runner exits without a verdict when the form is broken (eval/holdout.py:302-305, eval/holdout_place.py:503).
Nothing in tools/holdout stores or prints that line for a mode-run job.

proposal: apply runs/referee/pcb-n0h7/s7/holdout-form.patch (sha256 b9acd4ed354d8077..., 1 file, +10/-1):
    git apply runs/referee/pcb-n0h7/s7/holdout-form.patch
It (a) adds two comment lines to the usage text; (b) in the reader after verdict.json is written, reads
lines[-2]["width_form"] and writes <job>/width_form as "<form>: <limit_1B> of <scored> scored rows held to the
board's own widths, neck check off on <neck_check_false>", or "not stated" if the line lacks it; (c) show() prints
"[holdout] width form ..." when that file exists. The same lines[-2] JSON already carries "filters" on the
placement path (eval/holdout_place.py:497-498), read by the existing filtered(); the two keys sit in one object.
MODE NOTE: the patch header says file mode 100644, the file is 100755. `git apply` warns ("has type 100755,
expected 100644") and keeps the file executable: my test on a scratch copy (runs/lead/c160431/mode_check.sh)
read 755 before and after, exit 0. Please check `ls -l tools/holdout` still shows x after applying.

expected effect: tiers none (display only; the verdict and the month's count are unchanged); tokens none; risk low:
a summary line without width_form prints "not stated" (the try/except covers IndexError, ValueError, KeyError,
TypeError).

verify: `git apply --check` passes at HEAD 343a30b (my run this cycle); after applying, `tools/holdout --help` (or
the usage head) shows the two new comment lines; the next plumbing job's `show <id> full` prints a
"[holdout] width form C: ..." line. The Referee confirms it in the next hidden-test report.

rollback: `git apply -R runs/referee/pcb-n0h7/s7/holdout-form.patch`.
decision: accepted by the human on 2026-10-14
