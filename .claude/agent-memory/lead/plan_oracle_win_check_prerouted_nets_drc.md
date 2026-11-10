---
name: plan-oracle-win-check-prerouted-nets-drc
description: First core arm beating plain (E487 C 31 vs 45/45, designer bus held) — before calling a gain, count opens on non-held nets only, DRC by type, settings identical, where extra vias sit
metadata:
  type: project
---
When an arm is handed copper finished (designer bus held/locked) and beats plain on opens, the gain may be only the held nets pre-routed.
**Why:** E487 s3 reported C 31 vs plain 45/45 with +170 vias and no DRC column; KK-net opens not split.
**How to apply:** last/spare step = no-job per-connection rows: opens on non-held nets per arm, DRC by type, arm settings diff, where extra vias sit; plus the property the planner must copy (designer copper absent on new boards). Only then a version exp, whose step 1 replicates the oracle on a second board (karabas) same job. See [[plan-corridor-go-add-designer-arm]].
