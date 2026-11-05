---
name: plan-gpu-run-no-env-prefix
description: gpu-run refuses env-var prefixes and shell wrappers; a launch spec with "VAR=x tools/gpu-run ..." loses a builder step (E364 s2, 11-04)
metadata:
  type: feedback
---
A launch spec written as `E364_POPSCALE=8000 ... tools/gpu-run e364-34 uv run python router/x.py` cannot run: gpu-run
takes no env prefix and refuses wrapper shell scripts. The builder lost a step writing router/e364_launch34.py (sets
os.environ, runpy's the target) and waited for the driver to commit it.

**Why:** gpu-run starts only committed code under router/ or eval/, with no env passthrough.

**How to apply:** when a job needs env settings, spec a tiny committed launcher under router/ (or CLI flags) in a
prep bead the step BEFORE the launch, then the launch bead runs it by path. See [[plan-reuse-base-arm-rows-for-launch]].
