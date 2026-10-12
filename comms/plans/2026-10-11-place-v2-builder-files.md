GOAL. Write the board files and the manifest of the second placement set, place-v2 (the 36 boards of rule B), beside
place-v1's files, AS BYTE COPIES of your stored conversion output runs/builder/pl/<id>/, the way place-v1's files were
made (scripts/place_v1_build.py copies them from pl), pinned by a hash list. The human chose B on 2026-10-11 16:55
("B: build the second placement set of 36 boards beside the first; the headline stays on the first set"; request
comms/rfc/2026-10-11-second-placement-suite.md, part (vi)). Data work: no method line, it counts on none. Your files
are the input of the Referee's release step. The set is no suite before the Referee's RELEASES line; every number of
this step is informational.

WHAT CHANGED SINCE YOUR LAST STEP (word NOT-BUILT; rewritten at PLAN c20261011-183216). The repeat check was the
lead's fault and is gone: pcbnew gives a fresh random id to every item without one, so no two conversions are
byte-equal and none has to be. Copies of pl are taken instead of a fresh build because pl's files are the ones rule
B's fields and the pool's stored placed boards (runs/builder/pool-v2) were measured on. Your fresh build of the last
step (runs/builder/place-v2-build/work/, 36 folders) stays as the witness that the frozen conversion gives the same
content. The lead ran every check below on the stored files before ordering it (runs/lead/plan-183216/look.py and
runs/lead/review-182300/check.py): all pass. If one fails for you, that is a finding: report it, do not bend it.

LIMITS. One step, about 30 tool calls, foreground, each call under 10 minutes, nothing left running. Nothing routed,
no placer, no conversion (item 0 names the one exception), no edit under router/ or eval/, no tools/holdout call,
nothing read from or about hidden boards or the Referee's run folders. data/boards/ is git-ignored: witness files by
listing and hash, never by git status.

INPUTS. data/manifests/place-v2-candidates.json (.ids_B, .boards, .rules.B); runs/builder/pl/<id>/ and
runs/builder/place-v2-build/work/<id>/, each with the 5 files input.kicad_pcb, input.kicad_pro, reference.kicad_pcb,
reference.kicad_pro, fixed.json (other files there are not copied); your scripts/place_v2_build.py (probe, build,
repeat, table) and scripts/place_v2_uuidmask.py; data/manifests/place-v1.json and place-v1.SHA256SUMS (line form
"<sha256>  <id>/<file>").

ITEM 0 (reads only, before any write; into runs/builder/place-v2-build/README.md). For the 36 ids: the 5 files exist
in pl/<id>/ and in work/<id>/ (lead: 36 and 36); no folder data/boards/placement/<id>/ exists (lead: 0 of 36); none of
the ids is in place-v1.json's ids (lead: 0). A file missing in pl: word NOT-BUILT, the ids, stop. work/ missing or
incomplete: run your `build` into work/ once more (pcbnew only, 4 at once, CPUs 8-15,24-31 as your script sets
them), and copy nothing from it.

ITEMS.
1. A `copy` command in scripts/place_v2_build.py: for each id the 5 files from pl/<id>/ to
   data/boards/placement/<id>/ (shutil.copyfile; it refuses a folder that exists); then the sha256 of each copy
   equals its source's: 180 of 180.
2. The witness against the fresh conversion, one class per file and board, pl's file against work/<id>/'s:
   fixed.json and the 2 project files byte-equal (lead: fixed.json equal on 36); the 2 board files compared as lines
   after every match of [0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12} anywhere in a line is replaced
   by U (paths carry ids too: your mask missed 2 such lines on OpenHardwareExG_Shield_OpenHardwareExG_Shield):
   "equal", "masked-equal" (same lines, same order), "sorted-equal" (same lines, another order: pcbnew writes items
   in id order) or "differs". Lead's run: no "differs"; 22 boards in order, 14 sorted-equal. Sorted-equal says the
   same set of lines and no more: write it in those words.
3. runs/builder/place-v2-build/table.tsv again, one row per board: id, footprints, fixed, free (from the copied
   fixed.json; equal to the candidates' fields, lead: 36 of 36, or the board is named), per file the sha256 (first 12
   hex) and item 2's class.
4. data/manifests/place-v2.json: name "place-v2"; note "builder's files; no suite before the Referee's release
   line"; source "byte copies of runs/builder/pl/<id>/, copied once and pinned by place-v2.SHA256SUMS; not a fresh
   run of the frozen conversion (random ids), compared with one: see witness"; witness (item 2's class counts and the
   work folder's path); rule (the candidates' .rules.B text); ids (ids_B's order); count; boards (the candidates' 36
   entries plus item 2's classes); candidates 104; the candidates file's path and sha256; made_by (the script, bead
   and commit that wrote pl's files if a run card or README names them, else "not recorded": do not guess).
   data/manifests/place-v2.SHA256SUMS: 180 lines in place-v1's form.
5. tests/test_place_v2_files.py (fast, routes nothing): 36 unique ids; none in place-v1's ids; no repository shared
   with place-v1's boards (lead: none); 5 files per id; all 180 SUMS lines verify. Where
   data/boards/placement/<first id>/ is absent (a worktree: the folder is git-ignored) the hash test skips with that
   reason; in the main tree it must run: the "N passed" line with no skip goes into the README.
6. place-v1 untouched: its 175 SUMS lines verify (lead: 175 of 175 before your step); each of its 35 ids still has
   its folder; the visible folder count before and after (35, then 71).
7. Run card in registry/runs/ (registry/SCHEMA.md), README with the word in its first line, handoff.

WORD (fixed now, before any file exists).
- BUILT-36: 180 copies equal their sources; item 2 has no "differs" and every fixed.json and project file is
  byte-equal; items 4, 5 and 6 pass. Close the bead.
- BUILT-DIFFERS: as BUILT-36, but item 2 reads "differs" somewhere, or a fixed.json or project file is not
  byte-equal. The copies stay; each such board is named with its count of differing lines and the first 3 of each
  side in a file. Close the bead; what it means is the lead's and the Referee's to read.
- NOT-BUILT: a pl file is missing, a copy differs from its source, a target folder existed, or a place-v1 line does
  not verify. No manifest, no SUMS file; remove the folders you added; the bead stays in progress.
Do not replace a board, do not change rule B, do not edit a file's content, do not copy from work/.

DONE WHEN: the word is in the README's first line and in the handoff with one JSON summary line; under a BUILT word
the 180 files, the manifest, the SUMS file and the test exist.
