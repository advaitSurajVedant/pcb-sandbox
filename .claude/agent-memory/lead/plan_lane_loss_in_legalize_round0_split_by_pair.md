---
name: plan-lane-loss-in-legalize-round0-split-by-pair
description: karabas lane board 98 open vs 10 — the loss is legalize round 0 (126 shorts, 204 deleted); lane-side deletions are only 53, so split ALL shorts by pair before betting on one fix (E299→E305)
metadata:
  type: project
---
Lane board loss on karabas sits in legalize's first round (126 shorts, 204 deleted, then dangling clean 100), not in the rollback (E299 stopped 9/8). Of the 53 Freerouting wires deleted on a lane, 36 were the lane's own net — a same-net overlap that should not be a short.

**Why:** the builder's overlap split covered only deletions next to a lane (53 of 204); the other ~150 were never classed.

**How to apply:** E305 s1 classes all 126 shorts by pair (FR-FR, FR-lane same/other net, lane-lane) and checks the lane pieces' net in the 02-import snapshot before the fix, with a no-routing replay from that snapshot (stop if > 50 open). If it stops, the next target is the non-lane deletions. Also: the handoff said "karabas still running" but log.json was done 21:31 — read log.json at PLAN. See [[plan-stop-chasing-one-open-go-to-biggest-loss]].
