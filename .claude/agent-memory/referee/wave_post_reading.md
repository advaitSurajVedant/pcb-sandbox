---
name: wave-post-reading
description: What the e7 wave recorders' post reading held (status + row fields only) and what S6's successors must do instead; pcb-kjca closed 2026-10-13
metadata:
  type: project
---

Under e7 every place-v2 wave recorder (grid, placement-v4, joint-search-v2/v3; the later three load the grid's
`post`) stored after a wave only git status of eval/ and the rows' status fields. The archive blob check and the
same-tree / tree-rule reading sit in `check`, in every `pre`, and in the search recorder's `full` mode. So a wave
was covered by the next wave's pre, and the last wave of the grid's and placement-v4's runs by no reading of its
own run (pcb-kjca, report scoreboard/reports/2026-10-13-wave-post-reading-check.md; tools in runs/referee/pcb-kjca/).

**Why:** the lead asked before the track-width release's waves (S8 to S10) load these recorders again. No published
report claimed a post check and no verdict rested on it (placed-board hashes equal across placement-v4's runs;
eval/ at each last post recoverable from status + the written commit), but six runs have no archive reading after
their last wave.

**How to apply:**
- At S6 of [[track-width-rule-request]]: the successors' post = rows' status fields + the SAME tree_checks() as pre,
  with not_as_written and HEAD, for every wave and `summary`; a failing post sets the wave aside; every run-report
  generator stops on a post without it; tests must fail on the e7 shape (a post with status only). The paragraph is
  in scoreboard/reports/2026-10-13-track-width-release-plan.md ("WAVE READINGS FOR S6 AND S8 TO S10").
- Say "before and after every wave" in a report only of a part both readings hold; name the reading in key names.
- When asked what a recorder checked, tabulate the keys of the STORED records per reading kind (facts.py there),
  not the code alone; compare stamps with >= (readings of one command line share a second).
- A ruling of mine that says "pre and post" must be checked against the recorder before the first wave.
