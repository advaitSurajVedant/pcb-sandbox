---
name: own-finisher-v2 screen
description: pcb-hqkz job e14-own-finisher-v2-r1-20261031-1056-20261031-105509 still running at 12:36; env switches verified in spec argv
metadata:
  type: project
---

pcb-hqkz: spec argv has PCB_OWN_FINISHER=1 and PCB_FINISHER_R4=1 (checked 10-31 12:36). Job running (started ~11:18; 11:19-11:29 overlap with lead's stray E285 labels job: say so if a board looks time-limited).
NEXT: poll `tools/gpu-run --status <job>`, autopsy the run (name own-finisher@v2-e14-c1), compare with v1 (opens 128, clean 46, per-board DRC), verdict E269.
16:20 10-31: run dir is runs/wt/e14-own-finisher-v2-r1/runs/eval/own-finisher@v2-e14-c1/dev-v2-rs2 (30 of 56 boards, load 14); job out.log stays empty, normal. NEXT poll the same.
16:52 10-31: 35 of 56 boards done, still running. NEXT poll the same.
17:01 10-31: still 35 of 56 boards, running. NEXT poll the same.
17:06 10-31: still 35 of 56 (dir count), running. NEXT poll the same.
17:24 10-31: 48 dir entries (incl. non-board files?), still running. NEXT poll the same.
17:39 10-31: results.jsonl rows counted next line of memory; still running. NEXT poll the same.
17:52 10-31: 48 of 56 results rows, running. NEXT poll the same.
