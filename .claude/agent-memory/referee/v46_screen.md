---
name: v46-screen
description: pcb-olus CLOSED 10-23 02:37: v46 stopped after run 1 by rule (b) (45 vs 45, gained 0), line_gain no; slot free for pcb-d90n / pcb-yca1
metadata:
  type: project
---
CLOSED 2026-10-23 02:37 PDT (cycle 20261023-021959-c1). fr-keepout@v46 (registered 27206b2e) = v40 + --dangling-keep-
connected --dangling-trim-overhang --post-retries 2. Run 1 clean 45 (26/11/8) = v40's bar 45, lost [], outside [] ->
stop rule (b), job e11-v46-screen-20261023-001809 stopped, read_v46.py stopped mode -> line_gain no.
Report scoreboard/reports/e11-screen-dev-v2-v46.{json,md}; evaluated.txt 'fr-keepout@v46 27206b2 no'.

Beside fact (decides nothing): Horticulture still has track_dangling 1 on the scored board although candidate.log says
the post-retry trim trimmed it (retry 3 kept no) — builder lead, not a Referee fact to act on.

**Why it matters:** router line (fallback) has no gain over v40 from the dangling work; v40 stays provisional champion.
**How to apply:** the referee job slot is free; pcb-d90n step 2 still waits for the e12 record (eval/VERSION read e11
at 02:36); pcb-yca1 (bundle-core scoring) is the ready task. Stop sequence that worked: count rows in the WORKTREE
results.jsonl (main-tree runs/eval/<run> appears when the run ends), sha256sum -c, stop_check, append rule quote to
the bead, bare --stop, read tool (exit_code file reads "stopped"). Related: [[v44-screen]], [[pin40-move]].
