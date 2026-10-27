---
name: v41-screen
description: pcb-3zp4 (E169 fr-keepout-v41 score under e13): launched 10-27 02:06, job e13-v41-20261027-020609
metadata:
  type: project
---
Plan runs/referee/pcb-3zp4/{make_plan.py,plan.json,specs}: v40 e13 specs (from pcb-d7l7) with id fr-keepout-v41-e13-c<k>, router_commit HEAD 30ddd620 (fix is unconditional in widen_ses_to_class; candidate file fr-keepout.json is v52 with --e108-time, NOT used: spec command = v40's).
Not registered as candidate file; pending.txt has no v41 line for it (old fr-keepout@v41 was the tidy via-pass, evaluated "not screened").
NEXT: poll gpu-run status; autopsy each run; pre-rules in bd pcb-3zp4 notes (wavegen clean/0 shorts, ExG <19 open 0 shorts, P8000 <=17 open; per-board table for the 7 necked boards); then exp verdict E169; evaluated line "fr-keepout-v41 <sha7>". Whole job ~7h.
10-27 07:25: run 1 autopsy done (13 unclean, 352 opens: free 68 via 213 wires 65 walled 6); e14 VERSION now set, but release waits for job end; NEXT poll, autopsy c2/c3, verdict E169, then cut e14 (pcb-ke52).
- 09:20 10-27: v41 run1 done 06:59: 43 clean (v40 46/45/46), lost beast-phat, deskbot, flypi (no gains); run 2 in progress (no dir yet at 09:09, ends ~12:00); NEXT: if run 2 repeats the 3 losses, stop job, verdict E169 no-gain; scripts runs/referee/pcb-3zp4/cmp2.py
