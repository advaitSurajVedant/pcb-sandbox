---
name: plan-same-small-boards-lost-by-two-versions-tree-drift
description: Two different versions (v41 import fix, e190-v1 last pass) lost exactly the same 3 v40-clean small boards (beast-phat, deskbot, flypi) while their own changes tried 0 there -> suspect code drift since pinned v40, test 3 arms
metadata:
  type: project
---
When two unrelated versions lose the SAME v40-clean boards and each one's own change provably did nothing there (E178: v41 read-back clean; E190: last pass tried 0, pour tried 0), the common factor is the code they share that differs from the pinned v40 the Referee runs (new versions build from today's tree).

**Why:** E190 no-gain on 10-29 (free opens 54/62 -> 27, a real gain) was lost to beast-phat/deskbot/flypi 6/1/8 errors; v41 (10-27) lost the same 3 boards. Chasing each version's own change twice found nothing.

**How to apply:** first step of the follow-on = 3 arms on the lost boards, 2 runs each, foreground (small boards ~90 s): pinned v40, today's tree with all new switches off, the version. Arm 2 loses -> restore v40 code in the shared module; then every pending version (E203 v56 too) is suspect on those boards — tell the Referee to watch them (E208).
