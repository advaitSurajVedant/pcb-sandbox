---
name: plan-tmpdir-env-cached-multi-row-job
description: Per-row os.environ TMPDIR + rmtree after row kills row 2 (tempfile caches dir; E590 died after 1 row) -> proof must run 2 layouts in one process
metadata:
  type: feedback
---
A job script that sets os.environ["TMPDIR"] per row and deletes it after crashes on row 2: Python's tempfile caches gettempdir() on first use (E590 rerun 12-06, exit 1 after 1 of 9 rows). One-layout proofs pass and hide it.
**Why:** cost a 2 h machine slot and pushed the E591 launch.
**How to apply:** any launcher proof bead says "two layouts in ONE process"; fix = set tempfile.tempdir too. Check a running job's row count at the first PLAN after launch.
