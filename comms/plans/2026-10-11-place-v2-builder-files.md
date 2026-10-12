GOAL. Write the board files and the manifest of the second placement set, place-v2: the 36 boards of rule B, beside
place-v1's files, made by the frozen conversion that exists. The human chose B on 2026-10-11 16:55 ("B: build the
second placement set of 36 boards beside the first; the headline stays on the first set"; request
comms/rfc/2026-10-11-second-placement-suite.md, part (vi)). Data work: no method line, it counts on none. Your files
are the input of the Referee's release step (its make script will read them as eval/make_place_v1.py reads
place-v1's). The set is no suite before the Referee's RELEASES line; every number of this step is informational.

LIMITS. One step, about 40 tool calls, everything in the foreground, each call under 10 minutes, nothing left
running. A hidden-test job of the Referee may be live: route nothing, run no placer, at most 4 pcbnew processes at
once, every conversion under taskset -c 8-15,24-31 (the form in scripts/pool_v2.py). No edit under router/ or eval/,
no tools/holdout call, nothing read from or about hidden boards. Do not read the Referee's run folders.

INPUTS.
- data/manifests/place-v2-candidates.json (yours, pcb-msfx): .ids_B (36 ids), .boards (their fields), .rules.B.
- The conversion: eval/place_v1_make_input.py, function convert(unrouted, out_dir) (the frozen copy: import it, edit
  nothing); then eval/holdout_place.py, function finish(unrouted, d) (line 194: the second save by pcbnew and the
  project files; its docstring says it repeats scripts/place_canon.py's canon and fixpro).
- runs/builder/pl/<id>/: the conversion output your pool tables used (input, reference, fixed.json, project files).
  runs/builder/pool-v2/<id>/ holds placement-v4's placed board and row.json for all 36 ids (the lead's count).
- How place-v1 was done: scripts/place_v1_build.py (write), scripts/place_v1_verify.py, data/manifests/place-v1.json,
  data/manifests/place-v1.SHA256SUMS (175 lines = 35 boards x 5 files), data/boards/placement/<id>/ with the 5 files
  input.kicad_pcb, input.kicad_pro, reference.kicad_pcb, reference.kicad_pro, fixed.json.

ITEM 0 (before the 36 conversions; into runs/builder/place-v2-build/README.md).
a. The unrouted source board of each of the 36 ids = the same file the conversion in runs/builder/pl/<id>/ read.
   Name the file and key you take the path from. 36 of 36 exist, else stop: word BLOCKED-SOURCE, the missing ids.
b. One board (the first id of ids_B) in a work folder: convert(), then finish(). If importing eval.holdout_place or
   calling finish() is refused or fails outside the hidden-test tool, try no second way around it: use
   scripts/place_canon.py's canon and fixpro for all 36 and write "FINISH = place_canon" with the error text in the
   README. If convert() itself fails on this board: stop, word BLOCKED-CONVERT, the error text.

ITEMS.
1. scripts/place_v2_build.py (prints one JSON summary line; details to files): for each of the 36 ids, convert +
   finish into runs/builder/place-v2-build/work/<id>/, then copy the 5 files to data/boards/placement/<id>/. The ids
   are not in place-v1 (the lead's check: 0 of 36 in place-v1.json's ids, none of their folders exists under
   data/boards/placement); the script refuses to write into a folder that exists.
2. Repeat check: convert + finish the first 2 ids a second time into another work folder; the 5 sha256 of each equal
   the first time's.
3. runs/builder/place-v2-build/table.tsv, one row per board: id, footprints, fixed, free, per file the sha256 (first
   12 hex) and whether it equals the file in runs/builder/pl/<id>/, convert seconds, error. The fixed and free counts
   from the new fixed.json against the candidates file's fields: equal, or the board is named in the README.
4. For each board whose input.kicad_pcb, reference.kicad_pcb or fixed.json differs from pl's: the Referee's P0 check,
   as scripts/pool_v2.py runs it (python -m eval.placement), of the stored runs/builder/pool-v2/<id>/placed.kicad_pcb
   against the new files; pass or fail beside that board's stored row.json. No board differs: write that, skip.
5. data/manifests/place-v2.json: name "place-v2"; note "builder's files; no suite before the Referee's release
   line"; rule (the candidates' .rules.B text); ids (ids_B's order); count; boards (the candidates' 36 entries plus
   pl_equal true or false); candidates 104; the candidates file's path and sha256; conversion = every code file used
   with its sha256. data/manifests/place-v2.SHA256SUMS: 180 lines in place-v1.SHA256SUMS's form
   ("<sha256>  <id>/<file>").
6. tests/test_place_v2_files.py (fast, routes nothing): 36 unique ids; none in place-v1's ids; no repository shared
   with place-v1's boards; 5 files per id; all 180 lines of the SUMS file verify. Run it.
7. place-v1 untouched: the 175 lines of place-v1.SHA256SUMS verify (by your script), and
   git status --short data/boards/placement shows added folders only. Both into the README.
8. Run card in registry/runs/ (registry/SCHEMA.md), README with the word in its first line, handoff.

WORD (fixed now, before any file exists).
- BUILT-36: 36 boards converted; items 2, 5, 6 and 7 pass; every input, reference and fixed.json equals pl's.
  Close the bead.
- BUILT-DIFFERS: as BUILT-36, but at least one board's input, reference or fixed.json differs from pl's. The files
  stay as the frozen conversion made them; the boards are named with item 4's reading. Close the bead. What a
  difference means for rule B's membership is the Referee's and the lead's to read.
- NOT-BUILT: a conversion failed on a board, or item 2 found a difference (the conversion does not repeat). Write no
  data/manifests/place-v2.json and no SUMS file; remove the folders you added under data/boards/placement, so no
  partial set sits there; keep the work folder and the table with the error text; the bead stays in progress.
Do not replace a failed board by another candidate, do not change rule B, do not edit a board's content by hand.

DONE WHEN: the word is in the README's first line and in the handoff, with the summary JSON line; under a BUILT
word the 180 files, the manifest, the SUMS file and the test are in the tree.
