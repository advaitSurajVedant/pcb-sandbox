---
name: plan-long-job-defer-read-bead
description: For a multi-hour builder job, create its read bead now with bd --defer (ETA + ~30 min) and chain the next launch bead on it, instead of waiting or making a "wait" bead
metadata:
  type: feedback
---
When a builder job runs for hours (E482, ~6 h, 11-09), create the read bead at once with `bd create ... --defer "<ETA+30min>"`
(hidden from `bd ready` until then), title "Do now (no job)", and add the next experiment's launch bead with
`--deps <its no-job prep>,<read bead>` because the GPU slot is held until the job ends.
**Why:** a "wait/after job" bead idles the builder a step (see [[plan-bead-title-wait-word-idles-builder]]); a launch
queued before the slot frees is refused ([[plan-slot-busy-use-step-for-control-arm]]).
**How to apply:** also have the prep step before a launch write + dry-run the launcher, so the launch step is a bare
`tools/gpu-run` call ([[plan-launcher-edit-one-step-before-launch]]).

Update 11-09 (E482): the job finished ~35 min before the bead's defer. At PLAN, run `tools/gpu-run --status` first; if finished, `bd undefer <read bead>` and note where the rows actually live (E482 had no rows.jsonl: JSON list at end of out.log + per-arm autopsy.json under runs/builder/<exp>/).
