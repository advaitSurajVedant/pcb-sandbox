---
name: plan-exp-new-output-looks-refused
description: lab.py exp new prints a similar-list tail even on success; re-running it made duplicate E613 (12-09); check exp list before retrying
metadata:
  type: feedback
---
`lab.py exp new` output tail (piped through tail -3) shows only the similar list, which looks like a refusal even when the experiment was created. Re-running with --why-new created a duplicate (E612 + E613, 12-09; E613 stopped as duplicate).

**Why:** a duplicate costs an exp stop and clutters the records the owner reads.
**How to apply:** after any exp new, run `lab.py exp list` before retrying; never pipe exp new through tail. Related: [[plan-lab-refusal-is-argument-text]].
