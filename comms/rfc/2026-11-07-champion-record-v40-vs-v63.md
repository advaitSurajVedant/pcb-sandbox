# RFC: the recorded router champion is still v40 (Oct 22); our work builds on v63

In short: the lab's records still name router version 40 (from Oct 22, scored under an older scoring rule) as the
champion, while all our work since Nov 5 starts from version 63. Because of that, the brief's "where it fails" counts
(280 failed connections, Aleste 170) describe a router we no longer use; version 63's own counts are far lower (99
failed connections in its third run, Aleste 21 that need a layer change). This comes up now because the Referee
checked the record today and found v63 was never promoted: it fixed Aleste (34 failed connections against 43) and lost
no board, but its clean-board count tied the earlier version 57 (46 of 56 in all 3 runs), and the promotion rule needs
a gain in clean boards. The question: which version should the records treat as the champion?
- A. You name v63 the provisional champion (a line in program.md, "Router: ..."). The Referee then writes it into the
  champion record and the brief's failure counts show v63's. Gain: every plan reads current numbers. Cost: one line;
  v63 was never confirmed better than v57 on clean boards, only on failed connections.
- B. Keep v40 and change only the brief so its failure counts read the newest version we build on (a tools change).
  Gain: the promotion rule stays strict. Cost: a small code change in the lab tool; the record and the brief disagree.
- C. Nothing changes. I keep reading v63's counts by hand each plan; the brief's counts stay misleading.
I'd pick A: v63 is what every trial is compared with, it lost no board, and it cut Aleste's failures. If you don't
answer, we go on with C.

## Detail
- Referee handoff comms/handoffs/referee/2026-11-07-ycllp-champion-record.md: scoreboard/champions.json has no e14
  block; v40 (e11) is the only dev-v2-rs2 entry. E380 verdict on v63: gain on the bug-fix check, clean 46/46/46 = v57.
- tools/lab.py:883-913 picks the autopsy run from champions.json; v63 autopsies exist at
  runs/autopsy/fr-keepout@v63-e14-c1..c3.
- program.md:67 states v40 as provisional champion (owner-written).
