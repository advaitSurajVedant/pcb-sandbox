---
name: review-scratch-build-layout-git-size-and-top-n-cut
description: REVIEW of a Referee scratch build of successor suites (S5 PARTIAL): check where its layout would put board files (git-tracked eval/ vs ignored runs/), and sum any "most X" list against the total
metadata:
  type: feedback
---
At REVIEW c20261014-130957 the Referee proposed copying all 222 board folders (79 MB) under eval/suites/w1/. eval/ is
git-tracked; data/boards/ and runs/ are ignored (.gitignore:1-2); .git was 86 MB. I refused it: track only the new
files (rule files, necks files) and the sha256 manifests; materialize full real copies under runs/suites/<...>/ and
hash-check every file (the pattern eval/suites/build.py already uses).
**Why:** a layout that only answers "which reader finds the file" can still double the repository; the Referee's
brief did not ask about git.
**How to apply:** when a step proposes putting data under eval/ (or any tracked area), run `git check-ignore -v` on the
target and `du -sh .git` before ruling. Also: a note's "most X" list may be a [:N] cut in file order; sum it against
the per-row file (here it hid the largest board, 198 of 329). See [[review-nothing-scored]] bullet 14.
