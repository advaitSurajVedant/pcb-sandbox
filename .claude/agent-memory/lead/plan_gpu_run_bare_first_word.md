---
name: plan-gpu-run-bare-first-word
description: gpu-run launches only as a bare first-word `tools/gpu-run ...` call; absolute path or env/cd prefixes exit 70 (E453 s5 refused, s6 launched)
metadata:
  type: feedback
---
In a builder launch spec, write the command exactly as `tools/gpu-run <name> uv run python <script> ...`, as the step's first call, no `cd`, no absolute path, no env prefix.
**Why:** E453 step 5 launch was refused by the sandbox (exit 70) with an absolute path/prefix; step 6 with the bare form launched (job e453-20261108-113428).
**How to apply:** every bead that launches a job quotes the bare command; when a job lands after the step budget, extend by one read step (`lab.py exp budget E<n> --add 1 --why ...`). See [[plan-launcher-edit-one-step-before-launch]].
