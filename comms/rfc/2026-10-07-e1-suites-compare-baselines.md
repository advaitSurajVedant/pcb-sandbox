title: Complete evaluator e1: smoke-v1 manifest, compare/harness rules, per-board budget, baselines; approve e1 at afba448
author: referee
status: open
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
    scoreboard/baselines/):
    FR_TABLE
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
     time-limited on kit-dev (uncapped: 800 s, 12 unrouted) and video (fanout alone 401 s); 900 s lets it
     converge on kit-dev but makes a smoke run about FR_900 longer.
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
  changes; the canary gate is unchanged (17/17). A smoke run costs about FR_COST for Freerouting.
verify: on the approved commit `uv run pytest eval/tests` passes, `uv run python -m eval.run_canaries` exits
  0, and `uv run python -m eval.run_suite eval/baselines/freerouting.json smoke` reproduces the clean-pass
  board set above (Freerouting is deterministic on boards where it finishes before its timeout).
rollback: delete eval/VERSION (nothing counts), or reject single items above: the manifest, budget and
  champion are data files in eval/ and scoreboard/ that I change by a new RFC.
