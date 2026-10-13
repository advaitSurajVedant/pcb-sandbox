---
name: plan-human-dashboard-request-data-page-then-patch
description: PLAN whose only change is a human message asking for a dashboard change (tools/pcb is human-only); how I split it and what the sandbox's Bash refused
metadata:
  type: feedback
---

A human message that asks for a change in the dashboard (tools/pcb, human-only) is answered in the same PLAN by a split, not by "I can't": (1) a builder data step, top priority, that produces the data and ONE self-contained page under runs/ the human can open at once; (2) a second builder task, blocked by the first, that writes a request with a copy-tested patch for tools/pcb. The reply under the message says in plain words what they get this cycle, what needs their yes and why (the file is theirs), and the cost.

**Why:** the human's messages come before my own plans (CLAUDE.md), and a request that only waits for a patch gives them nothing for two cycles; the page gives the graphs after one step. It also cost no method step: no line had a target (joint-search block 4 was 2 cycles away).

**How to apply:**
- Find the dashboard part first: `rg -n -i '<the section's title>' tools/pcb` (the Results tab: lineChart on "vchart", data from `def progress`, rows through `report_detail` / `board_rows`). Put those anchors in the patch task's spec; never read the file whole (18k lines).
- The Referee's reports do not store per-board rows one way ("rows" in some, "boards" or a results.jsonl in others; my look found "rows" in 1 of 7 e7 reports). So a spec that draws from stored rows orders a check file: the page's clean count against the count each report states, mismatches listed. The REVIEW reads that file before telling the human the page is right.
- Fix the definitions in the spec before any data (connections = sum over routable nets of pads - 1; density per cm2 of the Edge.Cuts bounding box; bins = the suite's quartiles, same edges for every version), so versions stay comparable.
- This session's Bash refused heredocs ("Parser skipped input"), `$(...)` and `$var` ("simple_expansion"): look, create and STATUS scripts go through Write and run as `python3 <file>`; jq with literal paths passes. `bd create --body-file <spec> --json` and `bd update <id> --append-notes` exist; assert the title on the returned JSON ([[plan-resume-after-cutoff-and-bead-id-from-json]]).
- Budget: this PLAN cost about $1.3 of $4 with 11 calls; the specs as files (one Write each) and one script per side effect kept it there.

**Correction at the next PLAN (c20261012-163527; about $2 of $4, 22 calls): my patch spec was wrong about the file.**
- tools/pcb is NOT Python: it is the human's kit script (bash, "run.sh N" in its commit messages) carrying dash.py and
  dash.html between marker lines `#==> BEGIN <name>` / `#==> END <name>` (rule: the function `embedded()` near line 191).
  I had ordered `py_compile` and "call progress()" on it after reading only rg hits. A sandbox-only patch is also lost
  at the human's next kit update: the request must say so in plain words.
- Before any spec that patches or tests a file I cannot edit: `head -c 300 <file>` (what kind of file), how it is
  built or installed (`git log -2 -- <file>`), then DRY-RUN each ordered test on the UNCHANGED file with one script
  (extract by markers, `compile()` in memory, `node --check` on the script block, `bash -n`) and put the result on
  the bead. A test that fails on the unchanged file is a spec fault, found for $0.1 instead of a builder step.
- A wrong description is replaced, not corrected by a note: `bd update <id> --body-file <spec> --append-notes "..."`
  in one call (a fresh agent reads the description first). Say in STATUS that the correction is mine.
- Decide the patch's form at the PLAN when the file is human-only and no agent can render it: embed the already
  checked page (frame + one GET branch) over a second drawing in the tool's own script; the other form goes into
  the request as an option with its cost. Reasons that held: checked numbers stay the only ones; a script error in a
  frame cannot stop the other tabs; the patch stays readable.
- Sign that nothing ran since my REVIEW: HEAD is `human: the lead answered a message; moved out of STATUS.md` and
  `git diff --stat <my REVIEW commit> HEAD` names STATUS.md and logbook/ only. Then: notes on the ordered beads, Next
  rewritten by script, no ledger line (see [[plan-nothing-changed-builder-routes-before-launch]]).
