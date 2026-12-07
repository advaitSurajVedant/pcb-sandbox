---
name: plan-lab-permission-partial
description: lab.py approval refusals are per subcommand and change over time; exp new refused x2 on 12-07 early, worked at 07:56; version add still refused
metadata:
  type: project
---
On 2026-12-07 `lab.py exp new` (refused twice at ~05:00-07:45) worked at 07:56 as a plain standalone call; `lab.py version add` was still refused ("requires approval").

**Why:** session approval settings are per command pattern and the owner may change them between cycles without saying.

**How to apply:** each PLAN, retry a refused lab.py command once (plain, no pipes) before carrying work as unregistered steps; update the STATUS [human] line to list only what is still refused. Watch id collisions: an unregistered "e595" run dir existed before E595 was registered — point the new exp at a distinct runs/ dir. See [[plan-version-add-needs-approval]].
