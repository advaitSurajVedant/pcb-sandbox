---
name: review-chained-gpu-run-dies-sandboxed
description: REVIEW check for a launch step - a gpu-run chained after another command runs inside the sandbox and dies when the call ends (pid file < 1000, no heartbeat, exit 137); undefer for a bare relaunch, grant the step
metadata:
  type: feedback
---
A builder launch step can "succeed" while its job is already dead: `rm x; tools/gpu-run ...` does not match the
sandbox exclusion `tools/gpu-run *`, so the job starts in the call's pid namespace and is killed when the call ends.
Signs: runs/jobs/<id>/pid is tiny (31; host pids are ~1e6), no heartbeat file, out.log = "no process of this job was
left ... exit code 137" about a minute after launch.
**Why:** c20261016-204358: js7-on-r1 (pcb-auu0 step 2) died after 79 s; a deferred task would have idled until the
next REVIEW noticed. RFC comms/rfc/2026-10-16-gpu-run-refuse-sandboxed-launch.md asks the tool to refuse it.
**How to apply:** at every REVIEW after a launch step, `tools/gpu-run --status <id>` (bare) and `head` its pid file.
Dead at launch: `bd update <id> --status in_progress` + note with the exact bare command (alone in its Bash call),
count the launch step on the line but grant the relaunch step (not counted), History "gate due, not decided" if
at a gate. Builder specs that launch: write "run tools/gpu-run alone, nothing before it on the line".
Related: [[review_undefer_needs_in_progress_and_held_request]], [[review_confirm_yes_repoint_next_window_task_off_side]].
