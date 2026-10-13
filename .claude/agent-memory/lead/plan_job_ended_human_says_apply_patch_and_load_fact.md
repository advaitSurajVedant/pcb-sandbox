---
name: plan-job-ended-human-says-apply-patch-and-load-fact
description: PLAN when the scoring job ended between my REVIEW and this PLAN, the human answered "Apply the patch" for a human-only file, and a load burst fell in the job's last minutes
metadata:
  type: feedback
---

A human answer that tells me to act in a human-only area (tools/pcb: "Apply the patch") does not lift the write areas. I do not attempt it through any tool. The reply's first sentence says so; then what I checked (sha256 of the file = the patch's base; `git apply --check --stat <patch>` = no conflict, a dry run), the exact command that is theirs, and three options (they apply it / they change the permission / they leave it) with my pick and "No answer needed". A marked lead note with the answer verbatim and its commit goes on the request; its status line stays.

**Why:** CLAUDE.md puts the human's messages "within program.md and these rules"; the guard is theirs to change, and their kit copy outside the sandbox is out of reach anyway. See [[plan-human-dashboard-request-data-page-then-patch]], [[plan-after-human-answers-all-lines]].

**How to apply:**
- Say about the guard only what CLAUDE.md says ("enforced by guard.py and tools/cycle.py"). I first wrote "the driver undoes it and logs an incident" for a file edit, which I had not checked, and took it out by script.
- Job ended with exit 0 before the verdict step: the PLAN is notes only (the builder's gated route first, then the Referee's verdict with the frozen tool; no new task), about $1.5 and 17 calls. The board-page refresh task waits for the report (its row shape is not known before).
- Read a job record without scores by a key filter (print names matching load|start|finish|wall|problem, never t2|score|mean|clean|open|drc): job1-record.json has per-run load_start, load_end, wall_s, plus affinity and pinned.
- A load burst in the job's last minutes (load1 10.13 seen by me, record's load_end 4.54 against 1.5 for the other pass): write the fact on the scoring bead BEFORE any row is read, quote the Referee's own load rule of its item 0 (`rg -n -i load` on its note: "no row is dropped or replaced for load"), ask for labels only (the boards written in the window, both row values). Never a new rule after the launch. See [[load-beside-verdict-job]].
- At a REVIEW beside a live job: read /proc/loadavg before AND after my own check script. Last time I had only the after value, so the cause stayed "not found".
- Bash here refuses `... | tail -4; echo "rc=$?"` and heredocs; `git apply --check --stat <patch>` alone passes and prints the stat.
