title: Complete evaluator e1: smoke-v1 manifest, compare/harness rules, per-board budget, baselines; approve e1 at afba448
author: referee
status: accepted
problem: The e1 RFC (comms/rfc/2026-10-07-evaluator-e1.md, item c) left compare.py, suite manifests and the
  Freerouting smoke baseline for the next referee task. They are built (pcb-hju, commits dc5d5db, 83ac020,
  afba448). Building them settled details the e1 draft did not fix, and raised three questions only the
  human can answer (budget, initial champion, promotion before a dev suite exists).
  Evidence:
  - `uv run pytest eval/tests` -> 135 passed (about 105 s). Canary gate before each run: 17/17, 0 false positives.
  - smoke-v1 = eval/suites/smoke.json, sha256 cd725e12eca2c9f453d8c64cc3417a3e4eacd73ca9dbe90df16c81263d3d69ad:
    14 KiCad 9.0.8 demo boards (/usr/share/kicad/demos), levels L2 x4, L3 x8, L4 x1 (kit-dev-coldfire), L7 x1
    (video); 2 to 1458 required connections; 12 families. Selection: eval.sexpr parses it, its stripped
    input has 0 DRC errors under metrics.POLICY, not a test-set board (rule and exclusions in
    eval/suites/make_smoke.py). This is below the ~20 boards of architecture §11.1: smoke-v2 adds builder
    boards once pcb-yoo / pcb-0b8 land (bead pcb-lp6, which also builds dev.json).
  - Normalization finding: KiCad 9.0.8 drops `pcbplotparams/plotinvisibletext` and hidden `${REFERENCE}`
    texts (StickHub) when it saves a raw demo, so any router that saves through pcbnew failed T0 on every
    board. Suite inputs and references are therefore a KiCad resave of the source (eval/suites/build.py);
    after that, a pcbnew load+save changes nothing integrity sees (test_router_resave_changes_nothing...).
  - Teardrop finding: KiCad 9 stores teardrops as zones (flat_hierarchy 176, complex_hierarchy 165,
    custom_pads_test 6). Stripping only tracks/vias/fills left them in the input, where they mark where the
    reference's tracks met each pad and the DSN export turns them into planes (Freerouting left 108 of 114
    connections unrouted on flat_hierarchy; 0 after the fix). Inputs now drop them; routers may not add
    teardrops in e1 (integrity).
  - Footprint finding: KiCad's SES import re-applies the session's placement, rounded to the DSN's 0.1 um, so
    StickHub failed T0 by 30 nm. Integrity is right to flag any moved footprint; the Freerouting adapter now
    puts footprints back after the import. Any builder router that goes through DSN/SES needs the same step.
  - Short definition changed (please confirm): Freerouting runs tracks over copper text (the DSN carries no
    board text): sonde_xilinx (a "GND" text), flat_hierarchy ("1=>>" texts). KiCad 9.0.8 reports such a
    net-vs-netless contact as `shorting_items` when it visits the text first and as `clearance` (actual 0)
    otherwise. Two Freerouting runs with identical copper on flat_hierarchy got one of each, so counting
    the type gave T1 = 1 vs 0 for the same board (sonde_xilinx also flipped between runs). With the new rule
    both flat_hierarchy files score T1 0, T2 0.953, T3 5 (KiCad's raw short count: 0 and 1). T1 is now computed from the items' nets
    (eval/metrics.py count_shorts): every contact between two different nets counts 1, and netless copper
    counts only when one netless item touches two or more nets (k nets -> k - 1 shorts, a bridge). A single
    net touching text is a T3 error either way and its track is pruned before T2. Tests:
    eval/tests/test_metrics.py (a track over copper text with the text first or last in the file, a copper
    rectangle bridging two nets, both on real KiCad runs; synthetic reports for the either-type case). The canary gate is unchanged (17/17). Alternative: count every net-vs-netless contact as a
    short; that needs the "actual 0" parsed from clearance messages as the sole evidence of a T1 event.
  - Baselines on smoke-v1 (run by eval/run_suite.py, labelled informational until e1 exists;
    scoreboard/baselines/). Both runs: eval/ tree identical to afba448 (eval_commit 658e8e6 and d586259, not
    dirty), canary gate 17/17 with 0 false positives, no board subset, suite sha256 as above, KiCad 9.0.8.
    null-router (copies the input), null-router-smoke-v1.json: 14/14 T0 ok, T1 0, T2 0, T3 0, clean 0/14.
    Freerouting 2.4.1 (1 thread, 300 s/board), freerouting-2.4.1-smoke-v1.json, 13:51:52 to 14:08:32:

    | board | req | T1 | T2 | T3 | vias | s | note |
    |---|---|---|---|---|---|---|---|
    | test_pads_inside_pads | 2 | 0 | 1.000 | 0 | 0 | 3 | clean pass |
    | custom_pads_test | 3 | 0 | 0.667 | 0 | 2 | 4 | |
    | ecc83-pp | 20 | 0 | 1.000 | 0 | 0 | 4 | clean pass |
    | ecc83-pp_v2 | 20 | 0 | 1.000 | 0 | 0 | 4 | clean pass |
    | sonde_xilinx | 66 | 0 | 0.955 | 2 | 1 | 8 | |
    | complex_hierarchy | 112 | 0 | 0.688 | 4 | 0 | 11 | Freerouting left 10 unrouted |
    | pic_programmer | 125 | 0 | 0.936 | 3 | 0 | 7 | |
    | flat_hierarchy | 127 | 0 | 0.953 | 5 | 0 | 5 | |
    | carte_test | 177 | 2 | 0.537 | 101 | 3 | 9 | 2 shorts; 89 track_width |
    | multichannel_mixer | 200 | 0 | 0.000 | 42 | 0 | 88 | Freerouting left 160 unrouted; its 37 tracks fail track_width |
    | interf_u | 200 | 0 | 0.795 | 5 | 46 | 154 | |
    | stickhub | 226 | 0 | 0.748 | 79 | 42 | 52 | 72 track_width |
    | kit-dev-coldfire | 534 | 0 | 0.665 | 205 | 230 | 211 | time-limited (job_timeout 203 s), 116 unrouted |
    | video | 1458 | 0 | 0.329 | >= 423 | 679 | 220 | time-limited in fanout, 898 unrouted; T3 capped |

    Aggregate: T0 failures 0, total T1 2, mean T2 0.734, mean T3 62.1, clean pass 3/14. T3 is mostly
    track_width (544 of 869) and via_dangling (258). Two causes of track_width: Freerouting writes wires
    narrower than the DSN rule (stickhub's SES: 39 wires at 0.1124 mm and 1 at 0.09 mm, rule and board
    minimum 0.15 mm), and two boards' own netclass widths are below their minimum track width
    (multichannel_mixer netclass 0.2 mm vs minimum 0.3 mm; carte_test "pwr" 0.25 mm vs 0.254 mm), so any
    router that follows the netclass fails T3 there. I kept both boards: the rules are the board's, a router
    has to satisfy all of them, and a clean pass is still possible at the minimum width. Say so if you
    want boards with inconsistent rules excluded from smoke-v1 instead. video's T3 is a lower bound: KiCad's JSON report stops at 199 items for
    track_width and via_dangling (flagged in detail.capped_types).
    eval.compare, Freerouting (A) against null (B), 10k paired bootstrap, seed 0: 12 wins (all on T2), 2 losses
    (carte_test on T1; multichannel_mixer on T3, with T2 tied at 0); T2 +0.734 [0.574, 0.867], clean pass
    +0.214 [0.000, 0.429], T3 +62.1 [13.1, 130.7]; decision reject, "failed 1_integrity_and_no_shorts"
    (carte_test). The reverse comparison (null against Freerouting as champion) is also reject, "failed
    4_no_regression" (the 3 boards Freerouting passes clean). So under proposal 4 a candidate must have zero
    shorts on every smoke board and keep every board the champion passes clean; Freerouting itself does not
    meet that bar.
proposal:
  1. Approve e1 = the eval/ tree of commit afba448 (unchanged in later commits of this task; it supersedes
     d891a0d named in the e1 RFC, adding compare.py, run_suite.py, suites/, baselines/, kicad_py.py,
     PROTOCOL.md §4-9 and the T1 rule above). Human action: commit eval/VERSION containing
     `e1 afba448`. I then make one release commit that changes no score: metrics.EVALUATOR "e1-draft" ->
     "e1", PROTOCOL.md without its DRAFT line, report rows keep detail.shorts (raw KiCad count vs T1),
     and publish.py labels a run "e1" only if its eval/ tree equals the release's (today it checks the
     evaluator name only). Then I rerun both baselines so their status becomes "e1".
  2. Freeze smoke-v1 (sha256 above) as the smoke suite of e1.
  3. Per-board budget: smoke-v1 uses 300 s wall clock per board, one board at a time, on this machine
     (AMD, 32 threads, Debian 12; exact string in each run's meta.hardware). program.md has no per-board budget.
     Please put one in program.md "Budgets" or approve 300 s here. Trade-off: at 300 s Freerouting is
     time-limited on kit-dev (uncapped: 800 s, 12 unrouted) and video (fanout alone 401 s). At 900 s the
     adapter gives Freerouting a 611 s job_timeout (203 s at 300 s), so kit-dev gets closer to its uncapped
     result but still stops early, and video still cannot finish its first autoroute pass (767 s after the
     fanout). Cost bound, not measured: only kit-dev and video are time-limited at 300 s (Freerouting
     stopped them itself at 211 s and 220 s; every other board finishes in 154 s or less), so 900 s adds at
     most 2 x 600 s = 20 min. A 900 s Freerouting smoke run is at most about 37 min instead of 17 min.
  4. Initial champion: none exists yet (scoreboard/champions.json is absent). Proposal: null-router (copies the
     input) as the initial champion for every suite, with Freerouting 2.4.1 published as a reference baseline
     next to every report, not as the champion. Alternative: Freerouting as the initial champion (a candidate
     must beat it to be promoted at all).
  5. Promotions need the dev suite (PROTOCOL §6), and dev needs builder boards (pcb-lp6 blocked on pcb-yoo).
     Until then every decision is reject or inconclusive. Proposal: keep it that way (M1 is about trustworthy
     evaluation, not promotions). Alternative: allow promotion on smoke-v1 until dev exists.
  6. KiCad Python: kicad-cli 9.0.8 cannot export Specctra DSN or import SES, so eval/kicad_py.py runs KiCad's
     own pcbnew module (/usr/bin/python3, Debian package kicad 9.0.8+dfsg-1~bpo12+1, the same install
     tools/kicad-cli runs) for suite builds and the Freerouting adapter. It refuses any other pcbnew version.
     No new package; please confirm this is acceptable under "always tools/kicad-cli".
  Protocol details settled while building (now in eval/PROTOCOL.md; flag any you disagree with):
  a. KiCad-normalized suite cases without teardrop zones (above); manifests carry source, reference and input sha256 and every run
     verifies them, failing closed on a mismatch.
  b. Harness: candidate spec {id, command with {input} {output} {budget_s} {seed}, seeds}; process group killed
     at the budget; timeout, non-zero exit or no output = error (T0 false, T1..T5 None); project files the
     candidate writes are integrity-checked (editing the rules fails T0).
  c. Compare: the `copy` flag counts as T0 false; a board's T0 needs every seed; runtime is the last tie-break
     and needs a > 10% difference (wl_ratio and vias > 2%).
  d. Gate condition 3 also accepts a T3 interval below 0 (architecture §11.3 says "T2/T3 improve").
  e. Smoke may only reject or be inconclusive; promotion only on a suite with role "dev".
  f. No interquartile means yet (architecture §11.4 mentions rliable): means with paired bootstrap intervals.
expected effect: results become countable; baselines give the first reference numbers. One tier refinement (T1 and netless copper, above); no other tier definition
  changes; the canary gate is unchanged (17/17). A smoke run costs about 17 min for Freerouting
  (1000 s wall: 779 s router time, the rest canary gate and evaluation; one board at a time) and about
  75 s for the null router.
verify: on the approved commit `uv run pytest eval/tests` passes, `uv run python -m eval.run_canaries` exits
  0, and `uv run python -m eval.run_suite eval/baselines/freerouting.json smoke` reproduces the clean-pass
  board set and per-board flags above. Exact T3 counts may not reproduce: Freerouting's copper is not
  repeatable even on boards it finishes early (stickhub, 52 s: two runs differ by 2 of 516 segments, T3 81
  vs 79, same wirelength and vias). This is why baselines are compared by flags and paired tests, not by
  exact counts.
rollback: delete eval/VERSION (nothing counts), or reject single items above: the manifest, budget and
  champion are data files in eval/ and scoreboard/ that I change by a new RFC.
decision: accepted by the human on 2026-10-07
