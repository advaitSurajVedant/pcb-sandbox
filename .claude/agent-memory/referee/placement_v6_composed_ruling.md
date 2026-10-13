---
name: placement-v6-composed-ruling
description: pcb-c1ii (placement-v6 on place-v2 against placement-v4) - item 0 ruling done 2026-10-12 - composed rows allowed for boards whose placed board is byte-identical by my own two-pass placer check; what was fixed before any score, what waits, and the shape to reuse for a version that changes few boards
metadata:
  type: project
---

pcb-c1ii scores placement-v6 (38c2535 = placement-v4's command + --copper-contact) against the line's best
placement-v4 on place-v2 under e7. Item 0 (the RULING note) is DONE 2026-10-12 20:28: runs/referee/pcb-c1ii/ruling.md
(sha256 d201bae9db3081a6), handoff comms/handoffs/referee/2026-10-12-pcb-c1ii-item0.md. The bead stays OPEN. Items 1
and 2 wait for a lead note that starts ROUTES OPEN (after pcb-n4o3's run 3) and for the lead's word on four points
marked "for the lead to overrule". Read the next REVIEW before building anything.

The ruling: placement-v4's stored rows stand as placement-v6's rows on every board whose placed board passes MY
check (the builder's 33 of 35 / 34 of 34 is a prediction only). Fixed before any score:
- Check: placer from eval.e2e.tree("38c2535") through eval.place_suite.place() (no route), two passes, sha256 of
  place/placed.kicad_pcb against placement-v4's stored file in each of its 3 run folders, input and fixed.json too.
- Composed run i = placement-v4's run i rows + fresh rows of the changed boards, routed in their WHOLE plan waves
  (run ids placement-v6-place-v2-e7-c1..c3; builder's list = 2 waves, 6 in all, about 25 min).
- Companions (the waves' unchanged boards) are never the version's rows: one drift check (mean T2 within
  max(.03, 3 x spread) of the stored mean; a miss = no composed word, 3 full runs).
- Guard ("new T0 or T1 failure") read on fresh rows only; no 4th route whatever the scores; more than 9 changed
  boards = full runs. place-v1 guard carried with no route when 34 of 34 stand.

**Why:** identical placed bytes into the same pinned router give one distribution, so fresh rows on unchanged boards
add only noise, and that noise is not neutral: a flip board can read "becomes clean" (rule 2) or a stray short "a new
T1 failure" (line_gain no). program.md has no sentence on carrying rows, so the reading is mine and said so.

**How to apply:**
- Next steps when opened: step 1 (no routing) = the check tool and a composed-verdict tool, both tested on made-up
  folders and rows of this shape, then the two passes and the changed list (written once, hashed); step 2 = the
  waves, the verdict, the report. See [[place-v2-version-runs]] for the wave recipe and the tools to copy
  (gain_placement_v5_e7.py + new_failures, own_floor from gain_place_v2_e7.py).
- For any later version that changes few boards: the same ruling shape, and name in the ruling what would make the
  chosen way fail (here the drift check) with its consequence, before a score exists.
- Facts that made the ruling cheap (11 calls): place_suite has --boards; place() returns status, wall_s, placed;
  a stored board folder's placed.kicad_pcb equals its place/placed.kicad_pcb; placement-v4's placer takes at most
  3 s a board on place-v2 (cap 300); the plan's waves are in runs/referee/placement-v4-place-v2/plan.json.
- No placer pass beside a live scoring or hidden-test job, even pinned: it loads a machine whose rows are timed.
