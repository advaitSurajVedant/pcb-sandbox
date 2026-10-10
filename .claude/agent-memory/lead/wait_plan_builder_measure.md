---
name: wait-plan-builder-measure
description: In a wait PLAN before a suite release, find the builder's no-routing measurement by splitting the biggest filter of the suite manifest from the stored screen rows; field names and the jq join that passed
metadata:
  type: feedback
---

Before writing "builder: no task" a second time in a wait, open the suite manifest's .filter_counts, take the
filter that removes the most candidates, and split it by kind from the builder's stored rows in the same PLAN.
If the split leaves a class the stored rows cannot explain, that class is one no-line [measure] step that routes
nothing (the scorer's own check on those boards), and its counts go into the release request as a fact.

**Why:** At PLAN c20261010-150312 the place-v1 request was one cycle away with "at most 3 replacements" as the
only pool fact. One jq showed the P0 screen fails 80 of 139 human placements, 72 by overlap, 21 of them where
KiCad reports no free-part courtyard overlap. The human decides suite size at the release; that count was missing.

**How to apply:**
- place-v1: data/manifests/place-v1.json .candidates is a number (139), not a list. Per-candidate rows are in
  runs/builder/pl/: p0.jsonl (140 rows: board, pass, fails, causes as kind names only, no pairs), p0_vs_drc.jsonl
  (kicad_free_overlaps, kicad_overlaps_total), t0_canon.jsonl and route.jsonl (55 rows: only boards that passed
  P0, so a P0-fail board has no routing row). scripts/place_v1_build.py lines 22-26 name the files.
- Join two jsonl files by board in one jq: `jq -c -s 'group_by(.board) | map(add) | ...' a.jsonl b.jsonl`.
- p0.jsonl is the builder's script, not the scorer (eval/placement.py check gives box_overlaps pairs with mm2):
  the spec asks for the scorer's check and has a class "scorer says ok".
- Classes over a check's output: read the check's emit condition (the `if` above the append) in the same PLAN.
  My class c (a courtyard on both parts) could never occur: eval/placement.py:330 skips those pairs (KiCad's DRC
  compares them), so the builder's "class c: 0" was no finding and the REVIEW had to say so. I had cited lines
  337 and 384 from the docstring and not read 330. Split what the emitter does emit instead (here: one part
  without a courtyard, 142 pairs, or both, 83 pairs).
- The REVIEW of that step: one `jq -s` over rows.jsonl recomputes every count of the note (pairs sit under
  .pairs[] with .pa and .pb: fixed, courtyard, source); a count that fits an older one (21 minus 3 = ADR-0007's
  18) is the same number, not the same set.
- A Referee material step that adds files no spec ordered (a rebuild script, a guard): not an incident inside
  eval/; list them under Risks and make them an option of the request. Tests beside a live job, with no load from
  me: the Referee's tools/q logs under runs/logs/<date>-<time>-python3-*.log hold the dot lines (count the items,
  look for F or E).
- "Is the rejected thing a real collision?" (PLAN c20261010-153610): before the builder bead, two jq calls over the
  stored files answer the DRC half in the PLAN: `jq -s 'map(.violations[].type)|group_by(.)|map({k:.[0],n:length})'`
  over the boards' drc.json, and `.board.design_settings.rule_severities` grouped over their .kicad_pro (a type with
  0 items means nothing if its severity is ignore). The bead then asks only what DRC cannot say (same-net pads on
  each other, gaps, kinds of parts), with the DRC count as a contradiction check in its done-when. A join of two
  file sets by board needs jq `$var` (refused in my shell): that part is the builder's.
- A release-request spec asks the Referee for one sentence, from its own diff and import list, on whether the old
  release's rows (A/A runs, bar, gate rows) stay valid; I put the file count of
  `git diff --stat <release commit> HEAD -- eval/ scoreboard/tools` in the spec. Options get letters and a default
  each, and the request says a bare "accepted" means every default.
- After the pool split is done, the next no-routing builder measurement in a wait is the frozen router's own
  stored logs (PLAN c20261010-160200, pcb-j8g): runs/eval/<run>/<suite>/<board>/s0/ has candidate.log (one JSON
  line: fr_final, reroute, stitch, fallback with batches and end_left_s, total_s), cpu.json (wall_s, cpu_s,
  load_start, load_end, started, finished) and fr-work/freerouting.log ("finished with state: ... (elapsed: ...)").
  Read one board in the PLAN and put its numbers in the done-when. The dev-v1 suite's folder is named dev.
- `ls <suite folder> | wc -l` counts results.jsonl too once the first row exists: board folders = count minus 1.
- A note that cites a bead I am creating in the same PLAN goes after bd create, never in a parallel call (I wrote
  a placeholder id into pcb-npg and needed a second note).
- Load window, pinned or not: compare the per-CPU line of runs/state/load.tsv after the window with the line
  before, as the mean of each CPU group (job 0-7,16-23 against 8-15,24-31). Both groups up by the same points =
  not the job's pinned routing. ~/.cache/graphify-rebuild.log lists a rebuild per step commit without times
  (match entries to commits by file count); a rebuild is only a candidate while other rebuilds show no load.
  See [[load-beside-verdict-job]].
- A release step beside a live aa_runs job: the job takes from the main tree only eval/jobs/cpu_wrap.py and
  scoreboard/tools/check_router_pin.py (aa_runs.py lines 13, 34, 113; suites run with cwd = the worktree), so
  other eval/ edits are safe. Split material (suite file, frozen copy, pin, tests before and after) from the
  request step: the request cites the suite file's hash, and one suite file with a per-board field serves both
  of the human's options (keep or drop). See [[wait-cycle-tasks]] and [[plan-at-job-exit]].
