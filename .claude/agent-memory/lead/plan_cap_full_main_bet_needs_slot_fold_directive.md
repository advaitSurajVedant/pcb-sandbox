---
name: plan-cap-full-main-bet-needs-slot-fold-directive
description: Diagnose names the main bet's fix but 3 counted exps are open (lab.py refuses a 4th) → stop the unstarted lowest-value one, fold its directive into an open exp whose change covers it
metadata:
  type: feedback
---
When a diagnose (not counted) reaches its reading and the main bet needs a counted exp, but 3 are open, lab.py exp new
dies (hard cap, line ~396). Stop the unstarted, lowest-value bet (E117: finish, 0 steps, small bar) rather than one
with a running job (E108) or the learning bet. Keep its directive alive by relinking it (directive read --exp) to an
open exp whose change naturally does what the directive asks (D003 "move bundles together" → E115's rip-up moves the
blocker's bundle), and put both the directive's ask and the stopped exp's finding in that exp's task DESCRIPTION
(Done when), since builders skip notes.
**Why:** E116 → E118 on 2026-10-25: all three open exps were sole carriers; folding avoided an orphaned directive.
**How to apply:** check `lab.py exp show` of the receiving exp first; its check must still hold (same unit in both arms).
Past fan-out tries matter: run `exp similar` with mechanism words (E091 straight exit, E103/E104 via beside pad) so
why-new names them. Related: [[plan-owner-exp-over-cap-stop-superseded-bet]].
