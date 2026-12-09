---
name: plan-job-words-in-lead-files-not-check
description: E579 read words (DEV-GAIN/E2E-VIA) lived only in runs/lead/plan-*/esxo2_new.md, not the stored check; mixed table needed lead to pre-set the word by letter
metadata:
  type: feedback
---
When a job's words were defined after the exp was recorded (lab.py exp new/budget refused), they live only in
runs/lead/plan-*/ files and bead text; the stored check holds older step words. E579 (12-09): dev table mixed
(PSLab 0 v 7-9 x3, karabas 17 v 12) -> DEV-LOSS by letter; 120-ch EXTRA v74 run 25 under its band -> VOID, word
on bobc alone, bobc opens fell 26->16 but DRC 0->47.
**Why:** builder and Referee told "by the registered check" would find no such words, or invent one.
**How to apply:** at the PLAN where the job ends, `rg -n "<WORD>" runs/lead comms/plans`, compute the word by
letter from the rows, append it + the file:line to the read bead and the Referee bead; flag DRC rises beside
open falls. See [[plan-stored-check-cut-800-chars]].
