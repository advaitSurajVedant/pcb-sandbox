---
name: e9-rulesets
description: pcb-mrxc e9 clean rule — per-board rule sets (eval/rulesets.py), designer lists, KiCad 9.0.8 rule precedence facts, step status and NEXT
metadata:
  type: project
---
pcb-mrxc (P0, human-approved 2026-10-14, budget 3 referee steps). Step 1 DONE 10-14 (cycle 20261014-200509-c1).

Built: eval/rulesets.py (e9 content, NOT yet released) + eval/tests/test_rulesets.py (9 pass).
`uv run python -m eval.rulesets build <dev-v2|place-v2> runs/referee/pcb-mrxc/rs/<suite> --jobs 6` (~5 s a suite).
Staged per board: input.kicad_pro, input.kicad_dru, input.rules.json (value + reason), input.designer.json.
Checks: runs/referee/pcb-mrxc/check_dru.py (91/91: an injected track 0.01 under the widest net's min gets exactly
one track_width hit at that min; 84 boards exercise an "e9 width" rule); summarize.py writes
scoreboard/reports/e9-rulesets.md + e9-designer-errors.json.

Facts learned (KiCad 9.0.8, verified in runs/referee/pcb-mrxc/exp/):
- later .kicad_dru rules win; custom rules can go below board min_track_width / min_clearance and override class
  clearance; net-class track_width alone is NOT checked by DRC (so width needs a custom rule).
- intersectsCourtyard('REF'), memberOfFootprint('REF'), NetClass ==, hasNetclass() all work.
- Default class at priority -1 OUTRANKS named classes at priority >= 0 (eval/widths.classes_of) → width rules keyed
  on NET NAMES grouped by effective width, never on class names.
- Neither suite has designer copper (references are placed, unrouted): fine-pitch exceptions come from pad gaps.
- designer "capped" must count only types holding counted errors (silk/lib warnings hit 199 too and do not matter).

Numbers: dev-v2 56 boards (26/13/17 small/medium/large), 31 with designer errors; place-v2 35 (12/18/5), 17 with
designer errors (courtyards_overlap only). Capped designer lists (3, dev-v2): Horticulture annular_width,
badge2016 solder_mask_bridge, karabas-nano solder_mask_bridge.

Step 2a DONE 10-14 (cycle 20261014-204009-c1; handoff comms/handoffs/referee/2026-10-14-pcb-mrxc-step2a.md):
- Suite form "rs": eval/suites/rs/<suite>-rs/ (old case + 4 overlay files, sha256 each, successor_of old manifest
  sha); `python -m eval.rulesets freeze <suite> [--replace]`; reader eval/rs_cases.py (checked BEFORE w1).
- Designer list now has owner (item uuid → fp uuid) + at (fp uuid → [[x,y,angle,layer]]); left out only if same
  type + sorted uuids, entry used once, no drawn copper/teardrop zone, every owner fp at the same spot.
- Rows: T3_all + T3_drc_errors (= T3_all − left out, clean_pass reads it); boards with no designer list = e8 rules.
- Lesson: new DETAIL_KEYS go AFTER the form keys and test_w1_cases pins the order and count — update it there.
- Caveat: place_view default dest runs/suites/place-v2-rs is shared → concurrent place runs pass their own dest.
- test_p1_release red until 2b pins rulesets.py, rs_cases.py, eval/suites/rs/**, changed readers, test_rs_e9.py.
pcb-h325 2-i DONE 10-14: eval/connectivity.py + input.required.json (5th rs file, via freeze --replace; the freeze
rebuilds everything, back up the manifests first and diff shas). Lessons: old KiCad files repeat item uuids ACROSS
NETS → never key union-find on uuid alone (uuid|net|kind|pos); suite build renames repeated refs (CB1 → CB1_25) →
match by fp uuid before ref; place-v2 control must use reference.kicad_pcb (input has free parts moved).
pcb-h325 2-ii DONE 10-14 (c20261014-221729): eval/layout.py + input.layout.json (6th rs file; detail "layout"
{version on LEGAL copper, designer frozen}). Re-freeze recipe that proves old bytes: runs/referee/pcb-h325/s2ii_freeze.py
(backs up manifests, freeze --replace, diffs per-board sha256). Control boards: tmp/control/<full suite id>.kicad_pcb.
FINDING pcb-nxfh: designer copper on rs case AmpOne = T3 385, T2 0.28 under e9 (designer lists come from the
UNROUTED reference) — ask the lead before recording e9.
pcb-nxfh CLOSED 10-14 (scoreboard/reports/nxfh-designer-copper.md): 11 boards, no frame offset; 1928/3200 = stale
stored zone fills (refill fixes), 3 = designer track on a suite-netless pad; 1266 stricter rules (fab 922, KiCad
defaults misread as designer "own" edge 0.5/hole 0.25 122, KiCad 9 checks 188, class width as min 34). Lessons:
DRC of a KiCad 4/5 file ignores the rule set's .kicad_pro (no same-rules control); old files key parts as "module"
and name F.Cu Front/Top; fp uuids differ raw vs suite → match by ref. Waiting on the lead's ruling before 2b-i.
2b-0a (c20261014-225952, R1+R2 of comms/reviews/2026-10-14-review-c1-223635.md): rulesets.designer_sets(raw) +
board_rules(pro, own_keys) (all 91 raws KiCad 4/5, none sets edge/hole → edge 0.5→0.3 everywhere); eval/refill.py +
refill_pcbnew.py (system /usr/bin/python3 = pcbnew 9.0.8, same as kicad-cli; transplant ONLY fills by zone uuid);
tiers + designer_list refill rule-set boards; record runs/referee/pcb-mrxc/s2b0a.json, backup s2b0a/before/.
Lessons: kicad-cli 9 drc has no refill flag; pass ABSOLUTE paths to a pcbnew subprocess (LoadBoard → None);
a new track over a stored fill did NOT err in a test, a fill shifted 2 mm did (40+ zone clearance errors).
2b-0b RUN 10-14 (c20261014-232323): runs/referee/pcb-mrxc/s2b0b/control.py + transplant2.py, 91 boards 5 min;
R3 FAIL on CONTROL plumbing only: designer nets copied by name (auto-named nets differ raw vs suite) or by a per-net
pad vote (wrong when a raw net spans several suite nets) → T1 on 2, T-net on 5, 3 opens. Clean 2 (T0 computed) /
10 zone-excused. Lessons: pcbnew subprocess prints SWIG leak notes AFTER the JSON line (take the last "{" line);
designer stale fills trip integrity "fill outside outline" on added zones.
2b-0c RUN 10-15 (c20261014-235305, ~47 calls): s2b0c/transplant3.py (net per raw KiCad cluster, zone = one node,
contact audit, --no-r3) + control3.py; 91 boards 5m15s. Drops 0, renamed 0 → 2b-0b's "copied by name" cause was WRONG:
the 2 shorts are the designer's own (raw track net != raw pad net). Other fails: netless footprint copper drawings
(S-k9, misfiled T-net) 2 boards; R3 netless-drop opens 3 (1 join each). Clean 2 / 10 zone-excused, all small.
Stopped for the lead (PLAN: any short/net error/non-split open → stop) with proposal (a) designer shorts = facts,
(b) drawings = S-k9, (c) R3-drop opens like split opens → PASS. Lessons: SWIG proxies get a new id() per fetch → key
pcbnew items by m_Uuid; check a cause in the designer's file before blaming the copy.
R7 (10-15) accepted (a)-(c) → R3 PASS.
2b-i PART RUN 10-15 (c20261015-001936, ~58 calls): R6 split s2bi/r6.py (--tag=s2b0c|s2bi) + r6_read.py: fault real
but small (74Logic 0.65 mm TSSOPs). FIX in rulesets.make: pitch(), FINE_PITCH 0.65 → advanced gap at the pins, necks
unchanged; refrozen via s2bi/freeze_r6.py (backup s2bi/bak/rs; 25 boards' dru/rules/designer moved only). Control
rerun = s2bi/control4.py. Clean per band unchanged (10/0/0). LESSON: a part rule `A.intersectsCourtyard(ref)` matches
ZONES and long tracks crossing the courtyard → the loosened clearance spreads board-wide (zone fill at 0.10: mask
bridges +140 on 3 zoned boards, clearance errors move elsewhere). Diff counted types per board after ANY rule edit.
2b-i R8 DONE 10-15 (c20261015-005223, ~58 calls; handoff 2026-10-15-pcb-mrxc-step2bi-r8.md): part clearance =
rulesets.part_clearance_condition (pads of the part, never a zone; KiCad 9 reads 'Zone'); probe s2bi/r8_probe.py;
refreeze s2bi/freeze_r8.py (bak8); control5.py + r6_r8.py + r8_accept.py: all R8 checks met. stm32 "2-net group" =
lookup ignoring pad position (repeated pad numbers); 0 on 91 by connectivity.matcher. KiCad 9 can't test "spot inside
a courtyard", only "item touches it" -> inside-courtyard track-to-track loosening can't be written without the leak.
Bash: sed with -e chains and `for` loops get refused here; use cp + Edit, rg -c over explicit paths.
R9 10-15 (c20261015-011624, ~60 calls; handoff 2026-10-15-pcb-mrxc-r9.md): capped lists COMPLETED by tiles
(rulesets.complete_capped; margin 1 mm + pad sizes, 5 mm failed on badge's stacked pads): 1894/201/265; second split
identical; refreeze r9/freeze_r9.py (designer.json + rules.json summary keys of 3 boards only); control r9/control6.py
= R8 summary, 10/0/0. Scorer cap rerun in metrics.tiers (cap_unknown + flag "cap"); OPEN: 74Logic T2 lost one join,
suspect capped threshold 199 used for clearance (KiCad's is 499). Exclusions can't lift the cap (limit counts them).
R10 10-15 (c20261015-014951, ~53 calls; handoff 2026-10-15-pcb-mrxc-r10.md): metrics.TYPE_CAPS/type_cap (clearance
499 from r10/limits.py + probe_board.py; limits are SOFT, overshoot 530/524/200); rerun only adds (_vkey union, first
split asserted unchanged). Control r10/control7.py: = R8 but T3_all badge/karabas; 74Logic .544643 BY CHANCE: the
rerun never fires there (clearance counted); KiCad returns a thread-dependent subset at the limit (r10/repeat.py: 3
runs 518/517/516, 443 common) -> T2 .535714 or .544643 under identical code. Proposed (a) tile-complete every capped
type incl. counted, each capped prune round; (b) flag cap_counted. LESSON: before blaming a code change for a moved
number, rerun the same code twice on that board.
R11 10-15 (c20261015-022318-c1): rulesets.complete_types (copper tiles: tracks/vias by box within 1 mm, footprints by
pads+courtyard box or touching kept copper; max-multiplicity merge per key) + TILE_TYPES allowlist; metrics.cap_split /
complete_report / capped_types; first report + capped prune rounds; counted sorted (vsort). 74Logic 3 runs identical
(T2 .535714, T3 828, T3_all 924, deleted 1745); 814 clearance ⊇ 588 union; 81 extras re-checked whole-board after a cut
= exact. LESSON: tiles that cut wires make FALSE track_dangling (541 on prune rounds) -> connectivity types never tiled
(cap_counted, flag cap); pruning needs no completion for them (monotone badness -> same fixed point). Scripts r11/.
R12 10-15 (c20261015-031326-c1; scripts r12/): 74Logic 3 runs identical to R11 (same bad_hash e6da51d19b613261);
10-run KiCad union 630 held by the 814 list (union_more.py). gpu-run runs ONLY committed code and needs eval/ clean:
added eval/jobs/run_script.py (launcher for runs/referee/ scripts; uncommitted at launch -> control ran in-session;
2b-ii must exempt or pin it). LESSON: a copied control writes to rows/ -> mkdir it (lost one 455 s run).
R12 RESULT: all items 2a-2d MET (r12/accept.json): 72 uncapped boards = R10, 19 capped never down, karabas completes
(T3_all 292, 146 s), clean 10/0/0, max board 402 s. Awaiting the lead's acceptance. NEXT: 2b-ii (see handoff
comms/handoffs/referee/2026-10-15-pcb-mrxc-r12.md, "Next").
2b-ii PART 1 10-15 (c20261015-040054, ~68 calls, over the 60 stop -> no request): run_script.py deleted (R13);
cap_* keys in both DETAIL_KEYS; eval/tests/test_caps_e9.py; NEW eval/jobs/place_release.py (gpu-run entry for
eval.place_suite: score_release.py is router-only); e2e.CARRY_EXTS + LAYOUT_SUFFIX (placement rows had no layout).
NEXT = handoff 2026-10-15-pcb-mrxc-step2bii.md "Next" a-d (test line, pins via s2bii/pins.py, full run, request).
LESSON: the pin list + a 1-board run of both paths cost ~30 calls; start the background check at call 1-2.
2b-ii PART 2 10-15 (c20261015-042205): test line, PROTOCOL section 13, E9_FILES/E9_READER_FILES/rs_problems in
test_p1_release (blob ids from s2bii/pins.py), full run q log 20261015-042707-uv-5, request comms/rfc/2026-10-15-e9-release.md
(tools/pcb release_in = HIGHEST \be[0-9]+\b in a text naming eval/VERSION: never write a higher eN in a request).
NEXT = handoff 2026-10-15-pcb-mrxc-step2bii-part2.md "Next" (record, guard, six runs, tables) once VERSION reads e9.
(c) GREEN 10-15 (c20261015-043326, ~20 calls): 425/425 in 2 foreground q calls split by file (113 in 121 s +
312 in 271 s; logs 20261015-045018-uv-5, 045223-uv-4); request set open. LESSON: agent tooling left an untracked
empty `.claude/.cc-writes` in an rs board folder → test_rs_e9 red; `find eval -name .claude` before any full run.
addopts has -q: an extra -q hides the summary line.
STEP 3 RECORD 10-15 (c20261015-051844, ~45 calls): RELEASES e9/dev-v2-rs/place-v2-rs = ab2f80c ab2f80c (release commit
must hold VERSION e9: aa_runs checks meta evaluator = release commit's VERSION; c6588b2 reads e8). Guard
scoreboard/tools/e9_tree_rule.py (content = ls-tree ab2f80c, 1001 files). Plans runs/referee/pcb-mrxc/s3/make_plan.py
(specs | dev REV [name] | place | gate REV). NOT launched (builder job running). NEXT = handoff
2026-10-15-pcb-mrxc-step3-record.md "Next". LESSONS: scoreboard tests need `uv run python -m pytest` (plain pytest
can't import eval alone); joint-search-v2's command is "command" at e1d8e17 (registration), "command_v2" at HEAD;
the dev plan must name the commit WITH the e9 line, so it is written at launch (dev HEAD), never in the record step.
STEP 3b LAUNCHED 10-15 05:59 (c20261015-054856, 8 calls): job e9-dev-20261015-055912 (dev.json release_commit 147094a,
gate ok, dry run 0 problems). NEXT = handoff 2026-10-15-pcb-mrxc-step3b-launch.md "Next" (status; then place jobs one
at a time; then step 4 tables).
STEP 4 PREP 10-15 (c20261015-082506, ~25 calls): dev job v21 07:19 + v23 08:30 done, v25 running. Table tool
scoreboard/tools/e9_tables.py (rules in docstring; spec RUN_DIR[::TREE_REV], "::" since run ids hold "@"; place runs
need ::<job commit>) + scoreboard/tests/test_e9_tables.py. v21 tally 20/6/6 = lead's read. NEXT = handoff
2026-10-15-pcb-mrxc-step4-tool.md "Next". Guard on a worktree's working files = run the worktree's own copy.
STEP 4a 10-15 (c20261015-095502, ~15 calls): dev job exit 0; DEV TABLE PUBLISHED scoreboard/reports/e9-table-dev-v2
(v21 32 20/6/6, v23 35 21/8/6, v25 37 23/8/6). Place run 1 grid = job e9-place-1-20261015-100449, commit 56de720
(guard ok). NEXT = handoff 2026-10-15-pcb-mrxc-step4a-dev-table.md "Next" (runs 2, 3 one at a time; place table).
STEP 4b LAUNCH 10-15 (c20261015-144836, ~30 calls): run 2 exit 0; run 3 (joint-search-v2) job e9-place-3-20261015-161438,
commit 48deb73c (guard ok). Best word tool scoreboard/tools/e9_place_best.py (paired layout over boards clean in BOTH;
direction: side_by_side up, the other 3 down; default placement-v4). pcb-u99l plan runs/referee/pcb-u99l/screen.json.
NEXT = handoff 2026-10-15-pcb-mrxc-place-run3-launch.md "Next". joint-search-v2 run ~1 h (35 boards, 275 s stop, 4 jobs).
STEP 4c 10-15 (c20261015-165408, ~50 calls): PLACE TABLE + BEST PUBLISHED (e9-table-place-v2, e9-place-v2-best): grid 2,
placement-v4 13 = joint-search-v2 13 (same boards) -> best placement-v4 (rule 3; js-v2 worse on via spots). pcb-mrxc
CLOSED. pcb-u99l job 1 e9-u99l-pv6-20261015-171330 (commit 126ebb4d). h3 part 1 in eval/ (+ PROTOCOL §10 paragraph);
e9_tree_rule H3 list (4 paths, form "e9+h3"). LESSONS: a test whose cwd is eval/tests breaks `python -m eval.*`
subprocess tests -> run pytest from the root with paths; moving a live pin also breaks OLD guards' tests that compare
their frozen content to live pins (test_e8_tree_rule) -> run all scoreboard/tests after any pin edit.
NEXT (was): the lead's ruling on the 74Logic draw, then 2b-ii (DETAIL_KEYS cap_rerun/cap_unknown + test_w1_cases, tests for
type_cap + add-only rerun + complete_capped, pins, name request).
OLD NEXT (done): pcb-h325 step 1 (required connections for 91 boards from runs/fixtures/<id>/raw.kicad_pcb + before/after
table), h325 step 2 (T2 over them, 4 layout numbers, DETAIL_KEYS), then 2b: capped lists or flagged rows,
canaries (designer-only overlap clean; track near pad not clean; placed-part overlap fails P0; designer-open
connection; zone connection), pins, ONE rfc for eval/VERSION e9. Step 3: RELEASES line + 6-run gpu-run job
(v21/v23/v25 dev-v2; grid/placement-v4/joint-search-v2 place-v2). Step 4: tables, clean per size band first.
STEP 10-15 23:59 (c20261015-233055-c1): pcb-3pzo v30 SCREEN PASS (40 vs 35 every-run, +5, lost 0, +.004315); dev screen tool
scoreboard/tools/e9_dev_screen.py CFG (control cfg runs/referee/pcb-3pzo/control_cfg.json reproduces v25 r1 37/35). v31 job
e9-v31-screen-20261015-235817 launched with outside load ~9 (unpinned work drifts onto job CPUs; record keeps load_start).
NEXT = handoff 2026-10-15-pcb-3pzo-v30-word-v31-launch.md. LESSON: python -c refused; jq for JSON peeks.
STEP 10-16 00:25 (c20261016-000437-c1): v31 job running (poll only). pcb-w7nj prepared: make_confirm.py plan/gate
(gate also waits on the busy job's exit_code), verdict tool scoreboard/tools/e9_dev_gain.py (3 vs 3, A/A control 35/35
no). gpu-run dev rows land in runs/wt/<worktree>/runs/eval/... while running, copied to runs/eval/ at the end.
LESSON: jq --slurpfile refused and a refused part kills the whole Bash line → tiny checker scripts under runs/referee/.
STEP 10-16 01:35 (c20261016-011333-c1): v31 SCREEN FAIL (41 clean, +7, lost wavegen → G fails; pcb-gfqc closed). v30
confirm job e9-v30-confirm-20261016-013204 launched (ends ~04:05). v34 screen prepared (runs/referee/pcb-p9r8/
make_plan.py plan|gate; cfgs _v25 and _v30 with best_mean_T2 null until v30's 3-run mean is published). NEXT = handoff
2026-10-16-v31-word-v30-confirm-launched.md. Dev rows: results.jsonl at runs/eval/<run>/dev-v2-rs/ (tiers.T2_legal_completion,
tiers.detail.required); s0/ holds boards only.
STEP 10-16 04:24 (c20261016-041406-c1, ~25 calls): pcb-w7nj CLOSED v30 line_gain YES (37 vs 35 every-run, rests on
exactly 2 boards; mean of 3 .961033 = v30's bar, filled into pcb-p9r8 screen_cfg_v30.json). v29 -> evaluated.txt with its
REGISTRATION commit (git log -S id -- registry/pending.txt) + reports/fr-keepout-v29-superseded.md. v34 screen job
e9-v34-screen-20261016-042338 (ends ~05:45). NEXT = handoff 2026-10-16-v30-verdict-v34-launch.md.
STEP 10-16 06:16 (c20261016-053629-c1, ~30 calls): v34 SCREEN PASS vs v30 (44 vs 37, +7, lost 0, +.019375); confirm job
e9-v34-confirm-20261016-060843 (ends ~08:50; gain_cfg.json written before launch; make_confirm.py = w7nj's copy).
pcb-0frl (joint-search@v4, f51787f3) plan prepared, not launched. NEXT = handoff 2026-10-16-v34-screen-pass-confirm-launch.md.
LESSON: a screen "gained" count mixes boards the best NEVER made clean with its flip boards; split them in the In short.
STEP 10-16 08:51 (c20261016-083549-c1, ~25 calls): pcb-p9r8 CLOSED v34 line_gain YES vs v30 (43 vs 37 every run, +6, lost 0,
mean T2 .980091). pcb-0frl LAUNCHED: job e9-js4-screen-20261016-084954 (job commit 0bf541e6, ~1 h). NEXT = handoff
2026-10-16-v34-gain-js4-launch.md. Bash: a `for` loop is refused (simple_expansion) → pass several files to one jq.
STEP 10-16 09:48 (c20261016-093253-c1): pcb-0frl SCREEN PASS (js-v4 16 vs placement-v4 13, +3 medium, lost 0). pcb-2mk2
r2 job e9-js4-confirm-r2-20261016-094412; r3 after it (aa_runs.py is router-only: place confirms = jobs back to back).
Place verdict tool scoreboard/tools/e9_place_gain.py (1-run bar, placed-bytes layout filter), freeze record
runs/referee/pcb-2mk2/freeze.json. NEXT = handoff 2026-10-16-js4-screen-pass-confirm-r2.md. LESSONS: place_release
writes rows.jsonl into the MAIN tree as boards finish (born ~2 min after launch) → freeze a verdict tool BEFORE the
launch, not during the run; a control cfg's "out" stem must differ from the cfg's own name (it overwrote it).
POLL 10-16 09:58 (c20261016-095139-c1): r2 14/35 boards; place rows = runs/eval/<run>/place-v2-rs/rows.jsonl (one level
down); count lines only while running. NEXT = handoff 2026-10-16-js4-confirm-r2-poll.md.
POLL 10-16 10:08 (c20261016-100242-c1): r2 20/35. High load (38) from a builder job: check its pinning first (builder
fast loops pin 0-7,16-23 = cores 0-7; ours 8-15,24-31; siblings i/i+16). NEXT = handoff 2026-10-16-js4-confirm-r2-poll2.md.
POLL 10-16 10:16 (c20261016-101116-c1): r2 27/35 (~7 boards in 8 min). NEXT = handoff 2026-10-16-js4-confirm-r2-poll3.md.
STEP 10-16 10:30 (c20261016-101902-c1): r2 exit 0; r3 job e9-js4-confirm-r3-20261016-102837 (commit 7d5ff9be) beside a
builder job on disjoint CPUs. NEXT = handoff 2026-10-16-js4-confirm-r3-launch.md. LESSON: a job ending within ~10 min →
foreground `python3 runs/referee/wait_job.py <id> 560` (timeout 600000) lets the next launch happen in the same step;
a log tail prints the run summary (clean, T1) → read it as data, the frozen tool still decides.
