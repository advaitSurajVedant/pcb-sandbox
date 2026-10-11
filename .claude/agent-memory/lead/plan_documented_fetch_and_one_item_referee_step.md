---
name: plan-documented-fetch-and-one-item-referee-step
description: PLAN that reruns a NOT MEASURED builder measure through the data folder's own fetch script (network), with a fallback table fixed in the note, beside a Referee order of one main item per step after a turn-cap report
metadata:
  type: feedback
---

A measure that needs a file only a download can bring is ordered through the human's documented command, once, with a
fallback fixed before the data; and after a turn-cap report each Referee step carries one bead.

**Why:** PLAN c20261011-145603 (about $1.6, 16 calls; no letter, nothing scored). pcb-bouu had closed NOT MEASURED
([[review-tool-patch-in-request-and-missing-input]]). The data README (lines 30-34) is the human's instruction:
`bash ~/pcb-data/fetch-more.sh runs/fixtures raw.kicad_pcb`, dev-pool boards only. I read the script's 45 lines
(sparse fetch of SOURCE.json's pinned commit, names from pcbench/fixtures.json) and took the README as the permission
for that one command, said so to the human in Next ("FOR THE HUMAN, no answer needed"), not by an RFC. My own
reachability probe (`git ls-remote`) was refused: "requires approval", which a non-interactive session cannot get.
The supervisor's report on the Referee's 101 of 80 calls put "one main item per step" on both Referee beads.

**How to apply:**
- A network command from the lead's session is refused before it runs; do not plan on probing. Put the attempt in the
  builder's item 0 and fix in the same note what "refused" leads to: no other way to the files, error lines into the
  README, a FALLBACK table with its own classes and reading words, then a [human] line at the REVIEW.
- Rerun of a closed [measure]: `bd reopen <id>`, then one `bd update <id> --title "..." --append-notes "..."`; the
  note says which words of the description are VOID and for what exactly. Then `bd update <id> -p 0`.
- Downloaded human boards: measurement input only (no candidate reads them), under runs/ (`git check-ignore -v`),
  never copied into a committed folder; say all three in the note.
- A command with `;` that chains a local git read and a network git call is refused as a whole: keep them apart.
- Two in-progress Referee beads after a cap report: the one on the P0 path first even if it is the short one
  (the human's letter may come at any time), the verdict alone in the next cycle; a note on EACH bead says which cycle.
- STATUS Next rewrite with unchanged [human] lines: next.txt (2 lines) + apply.py with asserts on lines 55-60, one call.
