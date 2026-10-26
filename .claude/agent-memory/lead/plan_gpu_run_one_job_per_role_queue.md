---
name: plan-gpu-run-one-job-per-role-queue
description: tools/gpu-run refuses a 2nd job of the same role (line 145, exit 75); plan builder launches as a queue, defer each launch to the previous job's end
metadata:
  type: project
---
tools/gpu-run allows one running job per role (plus a global MAX_JOBS). On 2026-10-26 the E142 launch (pcb-3qf6) was refused at 09:04 because E140's job ran to ~17:30Z; machine had 32 cores at load ~3. RFC comms/rfc/2026-10-26-two-builder-jobs.md asks the owner for 2 per role.

**Why:** a launch task made ready while another builder job runs wastes a builder step (refused, nothing counted).

**How to apply:** when two experiments each need a long run, check `tools/gpu-run --status` for a running builder job; defer the second launch to the first job's estimated end (Z time, local = UTC-7), and fill the gap with in-step work (code + short dry + launcher committed). If the RFC is accepted, drop this. Related: [[plan-train-code-uncommitted-launch-next-step-budget]].
