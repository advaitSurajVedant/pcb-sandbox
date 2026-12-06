---
name: plan-inprogress-title-and-cluster-spearman
description: In-progress bead title pointing at a closed side bead captures the builder; a within-group rank gate can pass on cluster split alone (E590 12-06)
metadata:
  type: feedback
---
Two checks when a long job runs and a side bead follows it (E590, 12-06):
1. The builder claims its in_progress bead first. If that bead's title says "meanwhile do <closed bead>", retitle it (`--title`, `--append-notes`) to name the next side bead, and raise the side bead to P0.
2. A rank gate (Spearman >= 0.6) over layouts that sit in 2 clusters (2 at 43-45, 4 at 63-67) passes about 0.69 with random order inside clusters. Restricting to a subset doesn't fix it. Say in the bead description that the word is coarse only (it separates layouts about 20 opens apart). Validity: compare each rerun with its own earlier row, not with the arm's range.
**Why:** the advisor caught both before the beads went out. The old gate would have given SHORT-OK on noise.
**How to apply:** at every PLAN that adds a side bead or sets a correlation gate. Related: [[plan-side-bead-blocked-by-inprogress-launch]].
