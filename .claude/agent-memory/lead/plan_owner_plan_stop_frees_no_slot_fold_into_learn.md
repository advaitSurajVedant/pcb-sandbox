---
name: plan-owner-plan-stop-frees-no-slot-fold-into-learn
description: Stopping an owner-plan experiment (E142) frees no cap slot (cap counted E108 scoring + E140 + E145); fold the follow-up into the open learn exp as a step done during the job wait
metadata:
  type: feedback
---
lab.py's cap of 3 counts experiments that are scoring (E108 waiting for the Referee) and excludes the owner's own plan experiments (E142, E143 for D012). Stopping E142 did not free a slot: `exp new` refused ("3 open already: E108, E140, E145").

**Why:** brief line "OPEN EXPERIMENTS (3 of at most 3, plus 2 from the owner's plans)" — the "plus" ones are outside the cap.

**How to apply:** before planning a new exp after a stop, read which ids the brief counts. If the stopped one was an owner plan, put the follow-up into the open exp whose change it extends (here the learned side-by-side finder became E145 s5, the read moved to s6, budget unchanged), link the directive (`directive read D<n> --exp E<n>`), and append a note to the read task that its step number moved.

Domain lesson from the same PLAN: every layer-restricting plan (E142 full plan, E143 planes/via-300 trials, E145 ExG trial) cut vias but raised opens; on the failing boards we use too few vias (PSLab 17 vs designer 174, Aleste 498 vs 1041). Weigh via-cutting arms against that. See [[plan-diagnose-points-to-learned-model-fold-into-learn-read]].
