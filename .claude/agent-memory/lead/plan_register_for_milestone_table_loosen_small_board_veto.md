---
name: plan-register-for-milestone-table-loosen-small-board-veto
description: PLAN with 2 protected steps left and a milestone read only from a Referee screen on band X → registration rule must not veto on band-Y boards a known-unfixed loss will hit
metadata:
  type: feedback
---
When the next version's screen is needed mainly for a milestone table on one band (bcvs M2: 17 large boards) and
the registration rule vetoes on any lost board of another band (the 10 small/medium test boards), check whether the
steps since the last loss changed anything for the lost board. bcvs: NRC2016 lost in all 3 tries of step 7; steps
8-10 were speed only, so "none of the 10 lost" would most likely block v2 and the M2 table would never be read.

**Why:** the screen costs only the idle Referee slot (not measuring), and a lost board just makes line_gain NO
after run 1, while the milestone table is what decides whether the line parks after its last protected step.

**How to apply:** loosen to "at most N lost, each listed (nets, losing stage, core end time)" plus hard guards
(share bar, no short/integrity), say why in the spec, and tell the Referee to launch in the first step the version
is pending and the slot is free. PLAN c20261023-073524-c1. Related: [[plan-milestone-step-builder-subset-referee-screen-full-band]]
