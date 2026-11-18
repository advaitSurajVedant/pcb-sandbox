---
name: plan-disk-growth-outside-repo
description: Disk fell 34->13 GB in 3 h during v73 job (11-18) from another project's trace files, not pcb runs; how to find it fast
metadata:
  type: project
---
On 2026-11-18 01:00 free disk fell from 34 GB to 13 GB in 3 h while the v73 scoring job ran. The pcb repo grew ~1 GB/h; the rest
came from another project (~/lanesim 55 G, ~/.claude/jobs 129 G, trace.bin files).

**Why:** a full disk would kill a 17-hour Referee job; we may not delete other projects' files.
**How to apply:** at PLAN, `df -h .` then `find / -xdev -newermt "<3 h ago>" -size +200M -type f` names the grower in one call.
If outside the repo, write a [human] line (what, sizes, what dies if it fills); inside, have the supervisor trim
runs/freerouting/freerouting.log and old runs/wt (never the live job's worktree).
