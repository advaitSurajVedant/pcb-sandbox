title: Release request: placement suite place-v1 and its end-to-end scorer (34 boards, inner router fr-keepout v21)
author: referee
status: accepted
task: pcb-6wn step 3 (cycle 20261010-153610-c1)
needs: the human (a suite and scorer release; eval/VERSION is yours)

how to answer:
  One letter per option, for example "1A 2A 3A 4A 5A 6A". A bare "accepted" means every default; each default is
  marked. Options 1 to 5 are the lead's (bead pcb-6wn). Option 6 is mine: it came out of the check under "what
  stays valid" and decides whether the rows already scored under e6 still count.
  For this request nothing under eval/ or scoreboard/ was edited and nothing was routed or scored.

problem:
  No placement number counts yet. A placement version is judged only on a released place-v1 (program.md, "Method
  direction"; docs/PCB_END_TO_END.md section 4), and the placement line's gate 2 is due and waits for that number.
  The release material has been in the tree since d647f8a (eval/ and scoreboard/tools: 0 files changed since, my
  git diff). This file asks for the release and for six choices that are yours.

facts:
 a. The suite
  - 34 boards: eval/suites/place-v1.json,
    sha256 90f48f358a24ecad2a85ca57a930c784f872306c770949bcb34755c32402b678 (recomputed now).
    Five files per board under data/boards/placement; their hashes are in the suite file, taken from
    data/manifests/place-v1.SHA256SUMS (175 of 175 lines OK in the reference run's check, 35 boards).
  - Frozen input conversion: eval/place_v1_make_input.py,
    sha256 4497a49f6f7ec71bcd00774f3496c9cf7b70516149d50dfcaa6b9148d6c0858a (recomputed now). Below its header it
    is router/place/make_input.py at 4e8428f.
  - Pinned inner router (eval/e2e.py INNER_ROUTER, lines 44-47; the suite file's inner_router has the same values):
    fr-keepout v21, router commit f5d8428, eval commit cce1b7c (e6's release commit), 300 s, seed 0.
  - Keep rule, fixed in the bead before any row was read (suite file, keep_rule): a board stays when its reference
    placement passes P0 and the pinned router gives T0 ok, T1 = 0 and T2 = 1 on it; a board that fails is run once
    more, and failing both runs drops it. Dropped: anima_MotorDrive (T2 0.992126 = 126 of 127 connections in 2 of 2
    runs). Kept on one pass of two: none.
  - Reference run: the human placements routed by the pin and scored with e6's tiers (informational, one run per
    board; scoreboard/reports/2026-10-10-place-v1-reference-v21-e6.md and .json). On the 35: P0 fails 0, T0 fails
    0, T1 above 0 on 0, T2 = 1 on 34, mean T2 0.999775, T3 = 0 on 23, clean 22, no error row, none censored,
    longest router 238 s of 300. On the 34 kept: mean T2 1, T3 = 0 on 22, clean 22. Six rows hit kicad-cli's cap
    of 199 items on silk_over_copper (the report's capped_types).

 b. What the release covers
  16 files. The lead's command `git diff --stat cce1b7c HEAD -- eval/ scoreboard/tools` lists 11:
    eval/RELEASES (the e6 line itself), eval/e2e.py (the pin), eval/grid_pack.py (first fit, your answer B on
    comms/rfc/2026-10-09-grid-packing-no-fit.md), eval/make_place_v1.py (new), eval/place_suite.py (default suite
    file, hash check), eval/place_v1_make_input.py (new), eval/suites/place-v1.json (new), eval/tests/test_e2e.py,
    eval/tests/test_grid_pack.py, eval/tests/test_place_v1.py (new), scoreboard/tools/tiers_rescore.py (new; a
    checking tool outside eval/, so part of no evaluator tree).
  Five placement files were in eval/ at cce1b7c and have not changed since: eval/placement.py (the P0 checks),
    eval/e2e_kinds.py, eval/tests/test_placement.py, eval/tests/test_e2e_kinds.py, eval/tests/p0_fixtures.py
    (imported by the four placement tests only).

  What stays valid. The check is runs/referee/place_v1_release/import_closure.py (output import_closure.json).
  - THE SENTENCE: none of the 16 files lies on the path that scores a routed dev-v2 or dev-v1 board.
    Diff: `git diff --name-only cce1b7c HEAD -- eval/` lists 10 files, the 10 eval/ files above. Every other file
    under eval/ is byte-equal to e6's, whether it is imported or started as a subprocess.
    Import list: 90 modules of eval/ and scoreboard/ parsed, imports at any depth. The suite runner, the tiers and
    what scores with them (eval/run_suite, metrics, drc, integrity, compare, holdout, run_canaries, suites/build,
    jobs/aa_runs, jobs/cpu_wrap, jobs/score_release, and scoreboard/tools/score_release, report_candidate,
    noise_e5, rows_e5, bar_pairing, verdict_rerun, set_champion, compare_reports, check_router_pin) reach 29 files
    in all: beside themselves eval/geom, kicad_py, sexpr, baselines/publish, canaries/make and four __init__.py.
    None of the 16 is among the 29, and none of the 29 changed since cce1b7c. No module outside the 16 imports
    one of them. The lines that start a module by name (subprocess, importlib) name eval.run_suite, eval.compare
    and eval.baselines.publish only. The pinned router at f5d8428 imports eval.drc, geom, kicad_py, metrics, sexpr
    and eval.baselines.freerouting: all unchanged.
    The other direction exists and is meant: the placement files import metrics, drc, sexpr, geom, kicad_py,
    integrity, run_suite and compare, so a place-v1 row's T0..T5 are e6's tiers.
  - So a routed dev board gets the same row from the release tree as from cce1b7c.
  - Whether e6's rows COUNT under the release is a question of the name, not of the code. The name is a constant
    on the scoring path (eval/metrics.py line 23, EVALUATOR = "e6"), and eval/PROTOCOL.md section 1 (lines 44-47)
    says: "results of different evaluators are never compared with each other (§6 condition 5), so every champion
    and baseline is re-scored under e6", and a result counts as e6 only if its run's eval/ tree equals the release
    commit's apart from VERSION and RELEASES. Four places enforce the name: eval/baselines/publish.py line 52
    (against eval/VERSION) and lines 59-66 (the tree), eval/jobs/aa_runs.py line 150, scoreboard/tools/
    bar_pairing.py line 260. That is option 6. Under 6A and 6B the e6 rows stay valid: v21's 3 A/A runs (pcb-npg),
    its bar, the noise floors and joint-search-v1's gate 1 rows. Under 6C they are run again.
  - Not in this release: an end-to-end hidden test. eval/holdout.py does not import the placement scorer.

 c. After the yes, in order
  1. You: the letters in this file. eval/VERSION changes only under 6B or 6C ("e7").
  2. Referee, one commit, nothing routed: e2e.SCORER (reads "e6-draft" today) gets the release name; docstrings;
     eval/PROTOCOL.md gets its placement section (my rg finds no "place-v1" and no "P0" in it today); the pinned
     tests; `make_place_v1 --check`. Then the eval/RELEASES line that records that commit.
     Options 1B, 1C, 2B, 2C, 3B, 3C and 4B change the suite or P0 and come before this step. They change the
     hashes above, which I would restate in a short addendum here before the release commit.
  3. Referee, routes (tools/gpu-run, beside no other job): 3 A/A runs of the suite's first champion (grid floor
     plus the pinned router) for the suite's noise file.
  4. Referee: pcb-n03 step 2c-2b (reference and grid placements routed on the released suite).
  5. Referee: placement-v4's score (pcb-k9f). The lead then decides gate 2 of the placement line.

 d. Not checked
  - The frozen copy's test converts 3 of the 35 boards (copy and source give byte-equal files, and the stored suite
    files again). The other 32 were not converted again.
  - Stored runs keyed to the builder's manifest (sha256 d8931d1c...; place-v1-reference-v21-e6 and the grid check
    runs) cannot be resumed under the new default suite file: a new run id is needed. Their rows stay as they are.
  - 28 of the 38 placement lines of data/manifest.jsonl have license none or unclear (comms/plans/methods.md,
    Notes, placement: 22 none, 6 unclear). The lead's count; not recounted, and not split over the 34 by me.
  - Tests were not run in this step. Last runs at step 2: 372 items, 1 skipped, no failure, on the same eval/.
  - The builder's and the lead's counts under option 2 are theirs (informational); I re-ran none of them.
  - The import check reads import statements and lines that name a module. A module name built from strings at
    run time would escape it.
  - Why the pinned router returns after 61 s of 300 on anima_MotorDrive is not read.

options:
 1. Boards that can never be clean
    11 of the 34 carry DRC error items in their input: 234 items, 217 inside one footprint, 17 between fixed parts
    (the Teensy courtyards), 0 with a free part (suite file, input_t3 per board; the same 11 boards, kinds and
    counts as the builder's pcb-9d1). No placement clears them. In the reference run T3 minus input_t3 is 0 on
    every board but cat-trainer_teensy_base_pcb (track_dangling 1, from routing).
    A (default): keep the 34. The clean rate has a ceiling of 23 of 34; every report gives clean over the 34 and
      over the 23. T2 decides before T3, and in a paired comparison the same input items sit on both sides.
    B: drop the 11; 23 boards are left. With boards alike, the SE of a mean grows by sqrt(34/23) = 1.22
      (arithmetic, not measured). New suite file and hash; the reference rows exist already.
    C: select the pool by all errors: the same 23 plus at most 3 replacements unless a filter is widened. Pool
      (data/manifests/place-v1.json, filter_counts): 139 candidates - 80 (P0) - 3 (same-repo duplicates) - 17 (T2
      below 1) - 1 (not routed) - 2 (T1 above 0) - 1 (under 3 free parts) = 35. The 3 duplicates' errors are not
      read.
 2. P0 for a part without a courtyard (ADR-0007: it counts by the box of its pads)
    All informational, the builder's rows with the lead's counts:
    - 80 of the 139 candidates fail P0 on their human placement, 72 by overlap. KiCad reports a free-part courtyard
      overlap on 51 of the 72 and none on 21 (runs/builder/pl/p0.jsonl, p0_vs_drc.jsonl).
    - On those 21 (pcb-9cz; runs/builder/p0-ref-split/): the scorer fails all 21 on 225 pairs, each with a part
      that has no courtyard (142 pairs: one such part; 83: both); overlap 0.00213 to 187.87 mm2 (18 pairs under
      0.1 mm2, 169 at 1 mm2 or more); a fixed part in 97 pairs on 12 boards; 3 boards also have a part outside the
      area. (The table's column c_both_courtyard is 0 by construction, eval/placement.py line 330: no finding.)
    - KiCad's DRC of the 21 human placements, unrouted: 0 clearance, 0 shorting_items, 0 hole_clearance items.
    - Pad shapes (pcb-v9x, closed; runs/builder/p0-pad-shapes/): of the 225 pairs, pads of different nets touch on
      0; pads of one net touch on 12, all on Horticulture_Light_EQ_3-Band (VIA-0.6mm parts on U301, U401, U501);
      213 are apart (smallest gap 0.2292 mm, median 4.3745 mm). If only touching pads failed, 17 of the 21 would
      pass; the 4 others are Horticulture (those 12 pairs) and ThinkerShield, eeg_muscleboardv0 and
      kicad-esp8266-led-shld (a part outside the board area). The parts without courtyard, by pair count:
      ARDUINO_SHIELD 50, MHH-20_ABS_Plastic_Box_Holes_Only 45, VIA-0.6mm 36, MEGA_NOLINES 16,
      arduino_shield_with_holes 14.
    A (default): keep the pad box for this release. All 34 suite boards pass it; the 21 stay out of the pool, and
      a placer must keep pad boxes apart where these humans did not. By geometry (not measured): pad shapes lie
      inside their box, so a placement that passes A also passes B and C, and rows scored under A stay legal if a
      later release takes B or C.
    B: pad shapes in place of the box (17 of the 21 would pass, as counted above).
    C: parts without a courtyard are exempt from the overlap check (count not measured); pad collisions then show
      only in KiCad's DRC of the routed board (T1 shorts, T3 clearance).
    B and C need an edit of eval/placement.py with canaries, P0 again on the 139 references (59 pass today) and on
    the 34 suite boards, and the frozen-router check of each board that enters the pool (none of the 21 has a
    routing row). They can come with a later suite release.
 3. First fit in the grid floor (eval/grid_pack.py, ae6d3ee)
    The floor fits 27 of 35 (strict rule: 25) and 26 of the 34, with P0 fails 0 among the fits. On the 8 others of
    the 34 the grid champion has no placement, fails P0 and scores T2 = 0. Two readings are built in:
    the cursor stays where it was after a part placed out of order (the lead's), and the second scan is the same
    scan again from the top-left with an empty cursor, rows 0.5 mm apart, not the rows already laid (mine).
    A (default): as implemented.
    B: the cursor moves behind a part placed out of order.   C: the second scan uses the rows already laid.
    The fit count under B or C is not measured (a packer edit, its tests, then under 1 s a board).
 4. A pad rule beside P0 (docs/decisions/ADR-0007, line 48: not taken by the lead)
    A (default): not in this release.   B: add it (code and canaries first; then as for 2B).
    The one measured fact: pads of different nets touch on 0 of the 225 pairs above.
 5. Two additions of mine that no spec ordered
    eval/make_place_v1.py (rebuilds the frozen copy and the suite file; --check: a rebuild changes nothing) and the
    sha256 check in place_suite.run() (stops before scoring when a board file is not the suite file's). Both are
    tested by eval/tests/test_place_v1.py.
    A (default): keep.   B: remove both.
 6. The release's name (mine; eval/VERSION is yours)
    A (default, my proposal): the evaluator stays e6. The placement side gets its own scorer name, p1: a place-v1
      row says scorer p1, evaluator e6, inner router f5d8428 with eval cce1b7c. eval/VERSION does not change; your
      yes is this file's status line. eval/RELEASES gets a line "p1 <release commit> <approved commit> <this
      file>" (publish.py looks a line up by its first word, lines 30-33, so e6's line is found as before). No e6
      row is touched and nothing is run again. The dev suites stay scored from a worktree at cce1b7c, as today
      (the main tree's eval/ already differs from e6's), and place-v1 from the p1 commit. A new test keeps every
      eval/ file outside the placement set, PROTOCOL.md, README.md, RELEASES and VERSION equal to cce1b7c's.
    B: e7 = e6 plus the placement side, with a new sentence in eval/PROTOCOL.md: a routed board of smoke-v1, dev-v1
      or dev-v2 gets the same row under e7 as under e6, so e6 rows of these suites count as e7 rows. You commit
      eval/VERSION "e7"; I change eval/metrics.py line 23 (the label, the one edit on the scoring path), the four
      name checks named above, the release constants of the noise and row tools, and add tests. Nothing is run
      again. One tree scores every suite.
    C: e7 by the protocol as it is written: e6 rows are not compared with e7 rows. v21's 3 A/A runs (09:41:52 to
      14:43:00 on 16 CPUs, by the job's record in STATUS.md), its bar, the noise floors and joint-search-v1's two
      gate 1 runs (running since 14:55:54) are run again under e7. Same code, new draws.
    Why A: two names for two things. A later change of the placement scorer (2B, 2C, 4B) then never puts the
    routing suites' rows in question. The lead's order of work ("VERSION (human)") assumed a new evaluator name:
    that is B or C.

proposal (exact changes, made by me only after your answer; nothing in eval/ is changed now):
  With every default: eval/e2e.py SCORER = "p1"; docstrings of eval/e2e.py, place_suite.py, grid_pack.py and
  make_place_v1.py name the release; eval/PROTOCOL.md and eval/README.md get the placement section (P0 with the pad
  box, the pin, the suite file and both hashes, the keep rule, the clean ceiling 23 of 34, the first-fit floor, the
  rule that a place-v1 result counts as p1 only from the p1 commit's eval/ tree); one new test (option 6A's);
  then the eval/RELEASES line. scoreboard/noise/p1-place-v1.json after the 3 A/A runs.

expected effect:
  Tiers: no dev-v2, dev-v1 or smoke row changes (6A, 6B). place-v1 rows begin to count, P0 before T0.
  Tokens and machine: one Referee step for the release commit (tests about 3 minutes each, pinned). The 3 A/A runs
  route: the reference run's routers took 1049 s summed over 35 boards, and a grid run places 26 of the 34 (my
  estimate from those two numbers: under half an hour a run).
  Risk: the suite is 34 boards and 11 of them can never be clean (option 1); P0 is stricter than 21 human
  placements in the pool (option 2).

verify:
  `uv run python -m eval.make_place_v1 --check` changes nothing; sha256sum gives the two hashes above; the pinned
  pytest of eval/tests and scoreboard has no failure; `git diff --name-only cce1b7c <release commit> -- eval/` lists
  placement files, PROTOCOL.md, README.md and RELEASES only; the first released place-v1 row reads scorer p1,
  evaluator e6 and the pin.

rollback:
  Revert the release commit and remove the p1 line from eval/RELEASES. Under 6A no dev row, bar or noise file
  depends on it. Rows scored under the release stay on disk as informational.

lead note (REVIEW c20261010-153610; adds facts, changes no option and no default):
  - Recomputed by me: 34 boards, both hashes, the pin (eval/e2e.py line 45), 10 changed files under eval/, and
    from import_closure.json 29 files on the path that scores a routed dev board, none of them a release file and
    none changed since cce1b7c. The check's stored release_set has 15 names; the 16th, eval/tests/p0_fixtures.py,
    is imported by 4 test files only (my rg) and is in no closure, so the sentence under "what stays valid" holds.
  - Option 2B has two counts, and the text above gives the first only. 17 of 21 pass if any touching pads fail
    (the rule of my spec for pcb-v9x). 18 of 21 pass if only pads of different nets fail: Horticulture's 12
    touching pairs are all pads of one net, and that board has no other P0 reason (its pcb-9cz row: 36 reasons,
    all pad-box overlaps, no part outside the area). Informational, the builder's rows with my counts.
  - Option 6 is the Referee's, and I set no default beside its own. What each letter does to the work already
    done: A and B keep v21's 3 A/A runs and joint-search-v1's gate 1 rows, so the next Referee steps stay as
    planned (pcb-axx step 2, pcb-npg steps 2 and 3). C runs them again: the A/A job took 5 h 1 min and the gate 1
    job is 1 h into about 2 h (my estimate).
    Under A a line "p1 ..." enters eval/RELEASES. eval/baselines/publish.py finds a release by its line's first
    word (lines 30-33, read by me), and my rg finds one other reader of that file in the .py files of eval/,
    scoreboard/ and tools/: scoreboard/tools/tiers_rescore.py:268, which keeps the file's tail as run metadata.
    Shell tools and hooks were not searched.
decision: accepted by the human on 2026-10-10
