---
name: plan-learn-bet-count-data-on-disk-first
description: Before calling a learning bet data-starved, count designer copper in runs/fixtures raw.kicad_pcb (947 of 948 dev-pool boards have it); E062/E063 used 10-19
metadata:
  type: feedback
---
Before any learning bet (or a lesson saying "too few labelled boards"), count the data on disk: `rg -c "\(segment|\(via " runs/fixtures/ -g raw.kicad_pcb` (10-24: 947 files with copper, 878 with 50+, 496 with 300+; KiCad 5 format, kicad-cli pcb upgrade a copy). E062 (19 designer boards) and E063 (10) lost "for lack of labels" while all of these sat there since 10-11.

**Why:** the owner's D006 (10-24) said a couple hundred boards is the bare minimum and to think about data, format, method, score and environment first; our record showed we never used the corpus we had. Memory line "pcbench = unrouted + stats only" is true for ~/pcb-data/pcbench but not for runs/fixtures.

**How to apply:** a learn spec states its board count and split (by author; dev-v2/place-v2 authors out) up front; design note pattern in comms/plans/2026-10-24-d006-learning-design.md (E076). WebSearch is not permitted to the lead: cite published systems from knowledge and say so. See [[plan-learn-bet-fails-twice-switch-to-dense-target]], [[plan-designer-copper-check-exists-before-spec]].
