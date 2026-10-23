---
name: v46-screen
description: pcb-olus v46 screen LAUNCHED 10-23 00:18 (job e11-v46-screen-20261023-001809); stop check after run 1 ~02:35; scripts in runs/referee/pcb-olus/
metadata:
  type: project
---
LAUNCHED 2026-10-23 00:18:09 PDT (cycle 20261022-235633-c1). fr-keepout@v46 (registered 27206b2e) = v40's command +
--dangling-keep-connected --dangling-trim-overhang --post-retries 2. 3-run job on dev-v2-rs2 under e11 (release
88a24b80), bar = v40's 45 (26/11/8). Scripts: runs/referee/pcb-olus/ (copies of pcb-gw0s, constants + 2 beside-fields
in read_v46.py); frozen.sha256 holds 9 files.

NEXT: poll until runs/eval/fr-keepout@v46-e11-r1/dev-v2-rs2 exists; sha256sum -c from the root; stop_check.py; stop
or let_run per the rule quoted in the bead; read_v46.py; evaluated.txt line; champions.json only on YES.

**Why it matters:** this is the bundle-routing line's step 6 of 6; no gain parks the line.
**How to apply:** pcb-d90n step 2 (pin40 place run) also waits for this job to end or stop (one job per role).
Lesson: the JOB id exists only after launch — freeze plan side first, fill JOB, re-test, append hashes (playbook
draft screen-router-version-stop-after-run1, pitfall 13). Related: [[v44-screen]], [[pin40-move]].
