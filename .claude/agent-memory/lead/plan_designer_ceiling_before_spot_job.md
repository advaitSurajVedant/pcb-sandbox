---
name: plan-designer-ceiling-before-spot-job
description: E597 spot loop ran on USB-C/Flash where the designer layout itself leaves 1 open (E580); placement reach = designer-0 boards only (24-26 of 35); measure "none lost" before summing gains
metadata:
  type: project
---
E597 (12-08) spent a GPU job on USB-C and FlashProgrammer, boards where the designer's own placement leaves 1 open with our router (runs/e580/out/table.md); 0 clean, as [[plan-gain-in-opens-not-clean-count]] predicted. Nine of 12 unclean record boards are designer >= 1 or = ours (USB-C, Flash, LiPo 1; LED, TMC261, stm32 = ours; bobc 9, ExG 11, 120ch 14), one run each. Also: a spot = big parts pinned + placer re-fill from the record's setting (E594 method), not big parts moved alone; a check needs a word for every outcome (E599 lacked '>=23 with 1 lost').
**Why:** "never tried" picked the boards, not "designer 0, ours > 0"; and STATUS summed 21+2 though the repair was never routed on the 21 clean boards (13 of 35 layouts differ under the launcher).
**How to apply:** before any placement job, print the designer-layout opens of its boards and drop those >= 1 unless the open net differs from ours (E600); write a summed clean count as "if none lost, not measured" until one whole-pipeline run (E599) shows it; boards at the designer ceiling go to the router side (E579 v75 on e2e layouts).
