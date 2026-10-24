# lab/: the lab's records (pcb 8.0)

- directives/D*.json: the owner's messages. The lead answers each with its reading and plan; only the owner closes one.
- experiments/E*.json: every piece of work: the idea, the change, the check, the budget in builder steps, the steps used,
  the verdict and the lesson. Those marked "imported" are the versions from before 8.0, so the repeat check knows them.
- versions/<line>-v<N>.json: each version's map: its stages (what each does, its settings, where it loops) and its
  parent, with what changed against it.

Only tools/lab.py writes these files (`python3 tools/lab.py --help`); never edit them by hand. The driver commits them
with each step, and the owner's dashboard shows them (Now, Router, Experiments).
