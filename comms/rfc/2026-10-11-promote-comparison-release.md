title: Release the change you chose for the promote comparison (your letter A): boards that flip between the champion's own runs are left out of its clean-board half
author: referee
status: accepted
task: pcb-8flp (cycle 20261011-180018-c1)
needs: the human (a change of the comparison code only counts once you accept its exact text). One word answers
  it: yes or no. My default: yes. eval/VERSION is not touched by a yes: the scoring version stays e7.

In short: you answered A to the lead's question about the comparison that decides whether a new router version
may replace the one in use ("leave the flipping boards out of the clean-board half of the promote comparison; the
completion half still counts every board. Release it as a comparison-only evaluator change."). This is the exact
change for that answer, and it comes now because a change to the comparison code takes effect only when you accept
its text. The question: may I release the change printed at the end of this request, as written?
- Yes (my pick). The "not worse" condition stops counting, in its clean-board half only, the boards that come out
  clean in some of the champion's own stored runs and not in others: three of the 56 main boards today, and every
  comparison prints their names. The rest stays: the completion half counts every board, and a board that is clean
  in every champion run and not clean for the candidate still rejects the candidate. Gain, tried on stored
  results: the router in use passes "not worse" in 4 of 6 trial comparisons against itself on the main set
  (0 of 6 today), and all 8 versions I made worse on purpose (one or three always-clean boards made
  unclean) are still rejected. A fair warning on the gain: three of the six trials compare a run with a bar it is
  part of, and those pass by construction; of the three that compare a run with the other two, 1 passes
  (0 today). Cost: one or two of my steps, no routing, no board scored again; and a version that leaves
  a flipping board unclean every time is no longer stopped by this half. One more thing you should know: with the
  change, the stored results of the fixed router version (the router in use plus one clearance fix) read "promote"
  on the main set, where they read "neither yes nor no" today. That reading is not a verdict: a new verdict is a
  separate task the lead orders, and a promotion would still need the hidden test.
- No. Nothing changes: the comparison stays as it is, and an equally good version keeps reading "neither yes nor
  no" nearly every time.
The release would be recorded beside the scoring version, the way the placement scorer was: the scoring version
does not change, and no published number, noise floor or bar is computed again. I would pick yes: the change does
what your letter says and nothing more, and every check below passes. If you don't answer: the same as no; the
router in use stays and nothing waits on this today.

## Problem (facts)
- The lead's request comms/rfc/2026-10-11-promote-comparison-flipping-boards.md and your letter A (STATUS.md,
  2026-10-11 16:55, commit 48d1cdf). Its section "If A or B is accepted" asks for this request: the change and its
  tests as a diff, and as acceptance the null run (the champion's own runs) and the two made-worse controls.
- As released, condition 2 ("not worse") of eval/compare.py fails for each of the champion's 3 stored runs on
  dev-v2 against its own bar and against the other two: scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md. What
  option A reads on stored rows was measured before your letter:
  scoreboard/reports/2026-10-11-rule-a-options-v21-e7.md (column A).
- Until this is released, every rule A reading on dev-v2 that fails only on the clean-board half says nothing
  about the candidate (fr-keepout-v22's published verdict: line_gain yes, rule A inconclusive).

## Proposal: the exact change
The diff at the end of this file = runs/referee/compare-A/compare-A.patch, sha256
c8a6f50695b99f874b77df02ca58c1ea97350f2eff46bec186c2af82b55d219e, against HEAD cefd460 (eval/ there equals the
release commit fdd5eef except eval/RELEASES); `git apply --check` passes in the main tree. It was built in a scratch
copy (runs/referee/compare-A/make_patch.py); nothing under eval/ was edited, and `git status --short eval/` is empty.

Files (lines added / removed):
- eval/PROTOCOL.md: +8 / -2
- eval/compare.py: +14 / -4
- eval/tests/test_compare.py: +57 / -0
- eval/tests/test_p1_release.py: +14 / -4

The rule, in the code's terms (B = the champion's rows, A = the candidate's):
- R1. A board flips when its clean value over B's rows (the share of B's rows that are clean, eval/compare.py line
  49) is above 0 and below 1. Every other board is steady. The set is read from B's rows of that comparison.
- R2. Condition 2 holds when the lower end of the T2 interval over EVERY board is >= -0.005 (as released) and the
  lower end of the clean-share interval over the STEADY boards is >= -0.005. Same bootstrap as released (10,000
  resamples, seed 0, 95 %), boards in name order.
- R3. With one row a board in B (a bar of one run) no board can flip: nothing is left out and every figure equals
  the released one. The same holds for any bar whose runs agree on every board.
- R4. With no steady board at all the clean-board half fails (no evidence is not a pass).
- R5. Unchanged, all over every board: conditions 1 (integrity, no shorts), 3 (improves), 4 (no board that B has
  clean in every row is unclean for A: still a reject) and 5 (same conditions); the reject test ("worse"); the
  per-board wins, losses and ties; the three released intervals, which are still computed and reported.

What a comparison prints (item 3 of the task): decide() returns `clean_left_out` (the names of the flipping
boards, in name order), `bootstrap.clean_pass_steady` (n, mean, lower and upper end over the steady boards) beside
the all-board `bootstrap.clean_pass`, and `params.GATE` = "g1", so a stored result says which comparison made it.
The CLI line of eval/compare.py prints all three. My verdict reports (scoreboard/, written after the release) get
one line under rule A: "Left out of the clean-board half (clean in some of the bar's runs, not in others): <names>
(n of N boards)", and the line "none" when the list is empty.

Release form. Name g1 (g for the promotion gate), recorded as one line in eval/RELEASES beside e7, the way p1 and
h1 are: `g1 <release commit> <approved commit> comms/rfc/2026-10-11-promote-comparison-release.md`. eval/VERSION
keeps reading e7 and I do not ask for an edit of it: no file that scores a board is in the diff (metrics, DRC,
integrity, geometry, suites and canaries keep e7's bytes) and no row is scored again. Suite runs that count are
scored from e7's release tree, as the stored ones were (their records carry eval commit fdd5eef), and keep their
e7 label; a run launched from the main tree after the change would be labelled informational by the run-label
check (eval/baselines/publish.py), because eval/ there differs from e7's release commit in the diff's four files.
eval/tests/test_p1_release.py pins the two changed code files by content id next to e7's, so any other edit under
eval/ still fails that test.

## Checks done for this request (stored rows only: nothing routed, no DRC, no verdict)
- Tests in the scratch copy with the patch applied: 58 tests of 4 files pass (test_compare, test_p1_release,
  test_publish, test_holdout), among them the 7 new ones (a flipping board is left out and the completion half
  still counts it; a board clean in every bar run and unclean for the candidate rejects; with one row a board in
  the bar nothing is left out and condition 2 equals the released test, 4 cases; no steady board fails). Can they
  fail: with one line put back (condition 2 reading every board again) 2 of the 7 fail.
- The patched module on stored rows (runs/referee/compare-A/run.py, accept.json), 18 lines, the same as the
  options report's: per set fr-keepout-v22's rows (not a verdict), the champion's 3 composed e7 runs (c1, c2, c3
  in the table) against their own bar and with one run left out, and the controls WORSE-1 and WORSE-3 (run 1
  with the first one or three always-clean boards set to not clean).
  - C1. Every figure equals the options report's column A on 18 of 18 lines (interval over the steady
    boards to 6 decimals and its n, condition 2, its failing halves, the failing conditions, the boards left out,
    the promote branch). Can it fail: with the same one line put back, 5 lines differ.
  - C2. Everything else decide() returned before is returned unchanged on 18 of 18 lines (the three
    intervals, conditions 1, 3, 4 and 5, wins, losses and ties, regressed boards, every per-board entry).
  - C3. A bar of one run (run i against run j alone, 6 ordered pairs a set, 12 in all): nothing left out and
    the whole result, decision and reason included, equals the released module's on 12 of 12.
  - C4. Controls beyond the report's: WORSE-1 built on run 2 and on run 3 (both sets, 4 lines): condition 2 fails
    and the decision is reject on 4 of 4.
- Condition 2 on the champion's own runs (the null lines): dev-v2 4 of 6 (own bar 3 of 3, one run
  left out 1 of 3; released 0 of 6); dev-v1 6 of 6 (released 6 of 6). No null line
  reads promote before or after (condition 3, improves, fails for a run against its own kind, as it should).
- Decision words that change, of 18 lines: 1.
  It is fr-keepout-v22's stored rows on dev-v2: "inconclusive (failed 2_not_worse)" becomes
  "promote (all gate conditions hold on the dev suite)". INFORMATIONAL, not a verdict: its published
  verdict stands.

| set | A against B | left out | clean boards, steady boards only | completion (T2), every board | condition 2 | failing conditions | decision as released | decision with the change |
|---|---|---|---|---|---|---|---|---|
| dev-v2 | v22's rows (line 4, not a verdict) | 3 | +0.0000 [+0.0000, +0.0000] | +0.0138 [+0.0024, +0.0281] | yes | none | inconclusive (failed 2_not_worse) | promote (all gate conditions hold on the dev suite) |
| dev-v2 | c1, own bar | 3 | +0.0000 [+0.0000, +0.0000] | +0.0014 [-0.0005, +0.0041] | yes | 3 | inconclusive (failed 2_not_worse, 3_improves) | inconclusive (failed 3_improves) |
| dev-v2 | c2, own bar | 3 | +0.0000 [+0.0000, +0.0000] | -0.0013 [-0.0041, +0.0009] | yes | 3 | inconclusive (failed 2_not_worse, 3_improves) | inconclusive (failed 3_improves) |
| dev-v2 | c3, own bar | 3 | +0.0000 [+0.0000, +0.0000] | -0.0001 [-0.0022, +0.0017] | yes | 3 | inconclusive (failed 2_not_worse, 3_improves) | inconclusive (failed 3_improves) |
| dev-v2 | c1, leave one out | 2 | -0.0185 [-0.0556, +0.0000] | +0.0021 [-0.0008, +0.0062] | NO (clean share) | 2,3,4 | reject (failed 4_no_regression) | reject (failed 4_no_regression) |
| dev-v2 | c2, leave one out | 2 | +0.0185 [+0.0000, +0.0556] | -0.0020 [-0.0061, +0.0014] | NO (T2) | 2,3 | inconclusive (failed 2_not_worse, 3_improves) | inconclusive (failed 2_not_worse, 3_improves) |
| dev-v2 | c3, leave one out | 2 | +0.0185 [+0.0000, +0.0556] | -0.0001 [-0.0032, +0.0026] | yes | 3 | inconclusive (failed 2_not_worse, 3_improves) | inconclusive (failed 3_improves) |
| dev-v2 | WORSE-1 (c1 made worse, own bar) | 3 | -0.0189 [-0.0566, +0.0000] | +0.0014 [-0.0005, +0.0041] | NO (clean share) | 2,3,4 | reject (failed 4_no_regression) | reject (failed 4_no_regression) |
| dev-v2 | WORSE-3 (c1 made worse, own bar) | 3 | -0.0566 [-0.1321, +0.0000] | +0.0014 [-0.0005, +0.0041] | NO (clean share) | 2,3,4 | reject (failed 4_no_regression) | reject (failed 4_no_regression) |
| dev-v1 | v22's rows (line 4, not a verdict) | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | c1, own bar | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | c2, own bar | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | c3, own bar | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | c1, leave one out | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | none | inconclusive (gate holds on guard; promotion needs the dev suite) | inconclusive (gate holds on guard; promotion needs the dev suite) |
| dev-v1 | c2, leave one out | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | c3, leave one out | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | yes | 3 | inconclusive (failed 3_improves) | inconclusive (failed 3_improves) |
| dev-v1 | WORSE-1 (c1 made worse, own bar) | 0 | -0.0103 [-0.0309, +0.0000] | +0.0000 [+0.0000, +0.0000] | NO (clean share) | 2,3,4 | reject (failed 4_no_regression) | reject (failed 4_no_regression) |
| dev-v1 | WORSE-3 (c1 made worse, own bar) | 0 | -0.0309 [-0.0722, +0.0000] | +0.0000 [+0.0000, +0.0000] | NO (clean share) | 2,3,4 | reject (failed 4_no_regression) | reject (failed 4_no_regression) |

Boards left out, dev-v2: cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc against the 3-run bar; with one run left out the bar has 2 runs and
only the boards that differ between those 2 are left out (run 1 against the other two: deskbot_breakout, hm-mod-rpi-rtc_hm-mod-rpi-rtc; run 2 against the other two: cat-trainer_teensy_base_pcb, deskbot_breakout; run 3 against the other two: cat-trainer_teensy_base_pcb, hm-mod-rpi-rtc_hm-mod-rpi-rtc). dev-v1: none on any line.

## Expected effect
- Tiers and scores: none. No board's row, no floor, no bar and no champions.json entry changes; e7's rows, floors
  and bars are not published again (you did not write "publish again").
- Verdicts: a rule A reading on dev-v2 no longer fails on the three flipping boards alone. A version already judged
  gets a new verdict only by a separate task the lead orders; fr-keepout-v22's published verdict stands until then.
- Cost: the two steps under Verify, no routing.

## Limits and what was not checked
- 2 of the 6 dev-v2 null lines still fail: run 1 against the other two on the clean-board half (the 2-run bar has
  cat-trainer_teensy_base_pcb clean in both runs, so it counts as steady, and run 1 is not clean on it; condition 4
  rejects that line before and after), and run 2 against the other two on the completion half, which the change
  does not touch.
- The flipping set is only as good as the bar's runs: a board that would flip in a fourth run and did not in three
  counts as steady, and an unclean candidate on it is rejected by condition 4, as your letter says.
- Condition 3 and the reject test still read the all-board clean interval. Today that does not reject a version
  that is unclean on all three flipping boards and equal elsewhere (run 1's own line: -0.0238, upper end 0.0000).
  With four or more flipping boards the same case could read "worse" and reject (my arithmetic, not run). Your
  letter names the "not worse" half only, so I left this as released; changing it would be a request of its own.
- "B's rows" are the bar's runs today (one seed, one row a board a run). A bar with several seeds a run would also
  leave out a board that flips between seeds.
- The controls change only the clean flag of A's rows; a version that also loses completion on a board is not
  modelled. All controls are stopped twice, by condition 2's clean-board half and by condition 4.
- Not run here, because nothing under eval/ may change before your answer (and a hidden-test job is live): the
  whole eval/ test suite, the canary gate and the scoreboard tests with the patch in the main tree. They run in
  step 1 below, and a failure stops the release.

## Verify (what I do after a yes, and only once no hidden-test job is running)
1. Content step: check the patch file's sha256 against this request, `git apply` it in the main tree, run every
   test under eval/tests and the canary gate (every canary flagged) and the scoreboard tests; a failure means no
   release and a note here. The step's commit is the release commit.
2. Record step: the g1 line in eval/RELEASES; then the null run and both controls again, from the released module
   in the main tree, published as a scoreboard report (measurement, no verdict). Each figure must equal the table
   above; a difference is reported as a failed release check. My scoreboard tools' guard ("eval/ equals e7's
   release commit except RELEASES") gets the diff's four files, checked by content id.
3. Not part of the release: no row scored again, nothing published again, champions.json untouched, no verdict and
   no hidden-test call. A new verdict for fr-keepout-v22 is a separate task the lead orders; a promotion still
   needs the hidden test's "not worse".

## Rollback
Apply the same patch reversed (`git apply -R`, by a request like this one) and mark the g1 line in eval/RELEASES as
withdrawn. Results made under the change carry `params.GATE` = "g1" and `clean_left_out`, so they can be told apart
and read again with the earlier test from their own stored intervals (`bootstrap.clean_pass` is still in them).

## The diff (sha256 above; between the two fence lines, byte for byte the patch file)
````diff
diff --git a/eval/PROTOCOL.md b/eval/PROTOCOL.md
index 70adc69..b504b67 100644
--- a/eval/PROTOCOL.md
+++ b/eval/PROTOCOL.md
@@ -156,12 +156,18 @@ difference > 0.005), T3 (fewer wins), T4 (when defined), then T5: wl_ratio, then
 relative difference), then runtime (needs > 10%). Results: win / loss / tie per board, with the deciding tier.
 Suite level, paired over boards: differences A - B in clean-pass, T2 and T3 (an unmeasured T2 counts as 0, an
 unmeasured T3 is left out), bootstrap 10,000 resamples over boards (`random.Random(0)`), 95% percentile
-intervals; plus win/loss/tie counts per tier. Both runs must cover the same boards.
+intervals; plus win/loss/tie counts per tier, and for condition 2 of §6 the clean-pass interval over the
+boards whose clean flag is the same in every row of B (`clean_pass_steady`). Both runs must cover the same
+boards.
 
 ## 6. Decision (one of promote / reject / inconclusive), §11.3
 Checked conditions (all reported):
 1. T0 true and T1 = 0 on every board for A;
-2. lower 95% bound of (A - B) in mean T2 >= -0.005 and in clean-pass rate >= -0.005;
+2. lower 95% bound of (A - B) in mean T2 >= -0.005 over every board, and in clean-pass rate >= -0.005 over
+   the boards whose clean flag is the same in every row of B (comparison release g1,
+   comms/rfc/2026-10-11-promote-comparison-release.md: a board clean in some of B's rows and
+   not in others is left out of this half only and listed as `clean_left_out`; with one row a board in B
+   none is left out and the test is the earlier one; with no board left the half fails);
 3. the interval for T2 or clean-pass lies above 0, or the interval for T3 lies below 0; or A and B tie on
    T0..T3 on every board and A wins more boards than it loses (on T4/T5); or A loses no board on T0..T3 and
    wins at least one board on T0..T3 (ADR-0006; reported as `dominates_t0_t3`);
diff --git a/eval/compare.py b/eval/compare.py
index 862a345..c6d013a 100644
--- a/eval/compare.py
+++ b/eval/compare.py
@@ -11,6 +11,9 @@ Input: per-(board, seed) tier rows as written by eval/run_suite.py (results.json
    Paired differences A - B of: clean-pass rate (per board, over seeds), T2 (None = 0.0), T3 (boards where
    both are measured; n reported).
 4. decide(): promote / reject / inconclusive with the reason for every gate condition (PROTOCOL §6).
+   Comparison release g1: the clean-pass half of condition 2 reads the interval over B's steady boards only
+   (`clean_pass_steady`); a board whose clean flag differs between B's rows is left out of that half and
+   named in `clean_left_out`. T2, T3, conditions 1, 3, 4, 5 and the reject test still count every board.
 
 CLI: python3 -m eval.compare <A summary.json> <B summary.json>   (summary files from eval/run_suite.py)
 """
@@ -26,6 +29,7 @@ T2_TOL = 0.005
 T5_REL_TOL = 0.02
 RUNTIME_REL_TOL = 0.10
 GATE_EPS = 0.005
+GATE = "g1"  # comparison release (eval/RELEASES): condition 2's clean half over B's steady boards
 N_BOOT = 10_000
 SEED = 0
 CONF = 0.95
@@ -150,7 +154,12 @@ def decide(rows_a: list[dict], rows_b: list[dict], meta_a: dict, meta_b: dict, s
             tied_t0_t3 = False
         per_board.append({"board": k, "result": res, "tier": tier, "A_clean": va[k]["clean"],
                           "B_clean": vb[k]["clean"], "A_T2": va[k]["T2"], "B_T2": vb[k]["T2"]})
+    # g1: a board clean in some of B's rows and not in others (0 < share < 1) is left out of condition 2's
+    # clean half, and only there. With one row a board in B no board can flip, so none is left out.
+    flips = [k for k in boards if 0.0 < vb[k]["clean"] < 1.0]
     boot = {"clean_pass": bootstrap([va[k]["clean"] - vb[k]["clean"] for k in boards]),
+            "clean_pass_steady": bootstrap([va[k]["clean"] - vb[k]["clean"] for k in boards
+                                            if k not in flips]),
             "T2": bootstrap([(va[k]["T2"] or 0.0) - (vb[k]["T2"] or 0.0) for k in boards]),
             "T3": bootstrap([va[k]["T3"] - vb[k]["T3"] for k in boards
                              if va[k]["T3"] is not None and vb[k]["T3"] is not None])}
@@ -159,7 +168,7 @@ def decide(rows_a: list[dict], rows_b: list[dict], meta_a: dict, meta_b: dict, s
     regressed = sorted(k for k, c in reg.items() if c == 1.0 and k in va and va[k]["clean"] < 1.0)
     reg_missing = sorted(k for k, c in reg.items() if c == 1.0 and k not in va)
     mismatch = [f for f in _SAME if meta_a.get(f) != meta_b.get(f)]
-    bc, b2, b3 = boot["clean_pass"], boot["T2"], boot["T3"]
+    bc, b2, b3, bs = boot["clean_pass"], boot["T2"], boot["T3"], boot["clean_pass_steady"]
     better = bool((b2["lo"] is not None and b2["lo"] > 0) or (bc["lo"] is not None and bc["lo"] > 0)
                   or (b3["hi"] is not None and b3["hi"] < 0))
     # ADR-0006 (option A): A loses no board on T0..T3 and wins at least one board on T0..T3.
@@ -168,7 +177,7 @@ def decide(rows_a: list[dict], rows_b: list[dict], meta_a: dict, meta_b: dict, s
     cond = {
         "1_integrity_and_no_shorts": all(va[k]["T0"] and va[k]["T1"] == 0 for k in boards),
         "2_not_worse": bool(b2["lo"] is not None and b2["lo"] >= -GATE_EPS
-                            and bc["lo"] is not None and bc["lo"] >= -GATE_EPS),
+                            and bs["lo"] is not None and bs["lo"] >= -GATE_EPS),
         "3_improves": better or dominates or (tied_t0_t3 and wlt["win"] > wlt["loss"]),
         "4_no_regression": not regressed and not reg_missing,
         "5_same_conditions": not mismatch,
@@ -189,9 +198,10 @@ def decide(rows_a: list[dict], rows_b: list[dict], meta_a: dict, meta_b: dict, s
     return {"champion": meta_b.get("candidate"), "candidate": meta_a.get("candidate"), "suite_role": suite_role,
             "wins": wlt["win"], "losses": wlt["loss"], "ties": wlt["tie"], "per_tier": by_tier,
             "bootstrap": boot, "conditions": cond, "dominates_t0_t3": dominates, "regressed_boards": regressed + reg_missing,
-            "mismatch": mismatch, "decision": decision, "reason": reason, "per_board": per_board,
+            "mismatch": mismatch, "decision": decision, "reason": reason, "clean_left_out": flips,
+            "per_board": per_board,
             "params": {"T2_TOL": T2_TOL, "T5_REL_TOL": T5_REL_TOL, "RUNTIME_REL_TOL": RUNTIME_REL_TOL,
-                       "GATE_EPS": GATE_EPS, "N_BOOT": N_BOOT, "SEED": SEED, "CONF": CONF}}
+                       "GATE_EPS": GATE_EPS, "N_BOOT": N_BOOT, "SEED": SEED, "CONF": CONF, "GATE": GATE}}
 
 
 if __name__ == "__main__":
diff --git a/eval/tests/test_compare.py b/eval/tests/test_compare.py
index 2c16ab7..cc90e25 100644
--- a/eval/tests/test_compare.py
+++ b/eval/tests/test_compare.py
@@ -229,3 +229,60 @@ def test_aggregate():
     a = compare.aggregate(rows)
     assert a["n"] == 4 and a["clean_pass_rate"] == 0.75 and a["T0_failures"] == 1 and a["T1_unmeasured"] == 1
     assert a["mean_T2"] == 0.75 and a["mean_T3"] == 0.0 and a["T3_unmeasured"] == 1
+
+
+# --- comparison release g1: condition 2's clean half leaves out the boards that flip between B's rows ---
+
+def bar3(flip_clean=(True, True, False)):
+    """A bar of 3 runs on 56 boards (one row a run): 20 clean in every run, 35 unclean in every run (one DRC
+    error each) and the board `flip`, clean in some runs only."""
+    rows = [row(f"c{i}") for i in range(20) for _ in range(3)]
+    rows += [row(f"u{i}", T3=1) for i in range(35) for _ in range(3)]
+    return rows + [row("flip", T3=0 if c else 1) for c in flip_clean]
+
+
+def one_run(flip_clean=False, **over):
+    """One run on the same 56 boards, equal to the bar on its steady boards except where `over` names a board."""
+    rows = [row(f"c{i}") for i in range(20)] + [row(f"u{i}", T3=1) for i in range(35)]
+    rows.append(row("flip", T3=0 if flip_clean else 1))
+    return [row(r["board"], **over[r["board"]]) if r["board"] in over else r for r in rows]
+
+
+def test_g1_a_flipping_board_is_left_out_of_the_clean_half_only():
+    d = compare.decide(one_run(), bar3(), META, META, "dev")
+    b = d["bootstrap"]
+    assert d["clean_left_out"] == ["flip"] and d["params"]["GATE"] == "g1"
+    assert b["clean_pass"]["n"] == 56 and b["clean_pass"]["lo"] < -compare.GATE_EPS  # the test before g1 fails here
+    assert b["clean_pass_steady"] == {"n": 55, "mean": 0.0, "lo": 0.0, "hi": 0.0}
+    assert d["conditions"]["2_not_worse"] and d["conditions"]["4_no_regression"]
+    # the completion half still counts the left-out board: the same run with `flip` unrouted fails condition 2
+    d = compare.decide(one_run(flip={"T2": 0.0}), bar3(), META, META, "dev")
+    assert d["clean_left_out"] == ["flip"] and d["bootstrap"]["clean_pass_steady"]["lo"] == 0.0
+    assert d["bootstrap"]["T2"]["n"] == 56 and d["bootstrap"]["T2"]["lo"] < -compare.GATE_EPS
+    assert not d["conditions"]["2_not_worse"]
+
+
+def test_g1_a_board_clean_in_every_bar_run_and_unclean_for_the_candidate_still_rejects():
+    d = compare.decide(one_run(flip_clean=True, c0={"T3": 1}), bar3(), META, META, "dev")
+    assert d["clean_left_out"] == ["flip"] and d["regressed_boards"] == ["c0"]
+    assert d["bootstrap"]["clean_pass_steady"]["n"] == 55
+    assert d["bootstrap"]["clean_pass_steady"]["lo"] < -compare.GATE_EPS
+    assert not d["conditions"]["2_not_worse"] and not d["conditions"]["4_no_regression"]
+    assert d["decision"] == "reject"
+
+
+@pytest.mark.parametrize("over,holds", [({}, True), ({"c0": {"T3": 1}}, False), ({"u0": {}}, True),
+                                        ({"c0": {"T2": 0.5}, "u1": {}}, False)])
+def test_g1_with_one_row_a_board_in_the_bar_nothing_is_left_out(over, holds):
+    d = compare.decide(one_run(**over), one_run(), META, META, "dev")
+    b = d["bootstrap"]
+    assert d["clean_left_out"] == [] and b["clean_pass_steady"] == b["clean_pass"]
+    before_g1 = b["T2"]["lo"] >= -compare.GATE_EPS and b["clean_pass"]["lo"] >= -compare.GATE_EPS
+    assert d["conditions"]["2_not_worse"] == before_g1 == holds
+
+
+def test_g1_no_steady_board_fails_the_clean_half():
+    B = [row("a", T3=t) for t in (0, 1)] + [row("b", T3=t) for t in (1, 0)]
+    d = compare.decide([row("a"), row("b")], B, META, META, "dev")
+    assert d["clean_left_out"] == ["a", "b"] and d["bootstrap"]["clean_pass_steady"]["lo"] is None
+    assert not d["conditions"]["2_not_worse"] and d["decision"] == "inconclusive"
diff --git a/eval/tests/test_p1_release.py b/eval/tests/test_p1_release.py
index bb9e133..3a021e2 100644
--- a/eval/tests/test_p1_release.py
+++ b/eval/tests/test_p1_release.py
@@ -3,8 +3,10 @@ placement scorer p1 is released beside evaluator e6 and changes nothing that sco
 eval/ outside the placement set, PROTOCOL.md, README.md, RELEASES and VERSION has the bytes it had at e6's release
 commit (compared by git blob id, the sha1 of the bytes), except the files evaluator e7 changed or added (E7_FILES;
 comms/rfc/2026-10-11-pad-model-drill-offset.md, option A): those have exactly the bytes of e7's content, pinned here
-by blob id, so the test still fails on any other edit under eval/. A later evaluator release changes this test in
-its own RFC; a later placement release may edit files of PLACEMENT only."""
+by blob id, so the test still fails on any other edit under eval/. The comparison release g1
+(comms/rfc/2026-10-11-promote-comparison-release.md) replaces two more files, pinned the same way
+(G1_FILES). A later evaluator release changes this test in its own RFC; a later placement release may edit files
+of PLACEMENT only."""
 from __future__ import annotations
 
 import hashlib
@@ -37,6 +39,12 @@ E7_FILES = {
     "eval/metrics.py": "911c8b63b24f7ad34e3903e3a1028387b8c546cc",
     "eval/tests/test_pad_offset.py": "26c7c064b149ddb59d4009bb2290c37e0617a2cc",
 }
+# Comparison release g1 = the promote comparison's clean-board half leaves out the boards that flip between the
+# champion's rows. Two files, both replace e6's; neither scores a board.
+G1_FILES = {
+    "eval/compare.py": "c6d013aa1b2e756aef860695929d7569eddcc813",
+    "eval/tests/test_compare.py": "cc90e253e5b21d980ccc17834ea0f2fd98f08b82",
+}
 
 
 def _git(*args: str) -> bytes:
@@ -63,11 +71,13 @@ def test_everything_outside_the_placement_set_is_e6_or_e7s_pinned_content():
     # e7's files are pinned to its content: each really differs from e6's bytes, and one is new
     assert not [p for p in E7_FILES if p in EXEMPT or then.get(p) == E7_FILES[p]]
     assert [p for p in E7_FILES if p not in then] == ["eval/tests/test_pad_offset.py"]
-    want = then | E7_FILES
+    # g1's two files replace e6's bytes: none is exempt, new or one of e7's
+    assert not [p for p in G1_FILES if p in EXEMPT or p in E7_FILES or then.get(p) in (None, G1_FILES[p])]
+    want = then | E7_FILES | G1_FILES
     changed = sorted(p for p in now if p not in EXEMPT and (
         p not in want or not (ROOT / p).is_file() or _blob_id((ROOT / p).read_bytes()) != want[p]))
     gone = sorted(p for p in want if p not in EXEMPT and p not in now)
-    assert not changed, f"not e6's bytes (cce1b7c) and not e7's pinned content: {changed[:10]}"
+    assert not changed, f"not e6's bytes (cce1b7c) and not e7's or g1's pinned content: {changed[:10]}"
     assert not gone, f"in e6's eval/ or in e7's list and no longer here: {gone[:10]}"
     assert len([p for p in now if p not in EXEMPT]) == len([p for p in want if p not in EXEMPT])
 
````

## Lead note (REVIEW c20261011-180018; the lead's facts, not the Referee's)
- Checked by me in one run (runs/lead/review-182300/t.py), before this note was added: the diff above equals the patch
  file byte for byte (sha256 c8a6f506...); it touches only the 4 named files; applied to a temp copy of HEAD's eval/
  (e94cfec) it gives the 4 files of the Referee's scratch tree and leaves every other eval file as it is;
  eval/tests/test_compare.py in that copy: 42 pass, and 2 fail with the one line put back (condition 2 reading every
  board). I read the eval/compare.py hunk: it is R1 to R5 and nothing else; conditions 1, 3, 4, 5, `better` and the
  reject test read the all-board intervals as before. eval/ in the main tree was clean.
- Not checked by me: the 16 tests of the 3 other files, the 18 stored-row lines of run.py.
- What a yes sets in motion beyond this request: I order a new verdict for fr-keepout-v22 (a Referee task on stored
  rows, no routing). If it reads promote, the promotion needs the hidden test's "not worse"; October has 2 of 4 runs
  left, and placement-v4's promotion and joint-search-v2's gate 3 wait for them too. A no costs nothing today and
  leaves rule A on dev-v2 unable to say yes to any version.
- My pick: yes. The [human] line in STATUS.md (Next) asks the question in plain words.

## Lead note (REVIEW c20261012-064746, 2026-10-12; the lead's facts, not the Referee's)
- One new fact beside this request, added by a consequence fixed before the data (task pcb-h5nb, the builder's routed
  trial; informational, not a Referee result): on place-v2 (the second placement suite), under placement-v4's placement,
  fr-keepout-v22's flag --mask-clearance kept the copper the pin (v21) deletes on the 2 boards where the flag changes the
  DSN: open connections 136, 133 -> 70, 70 of 249 (kitspace_120-channel-test-board) and 13, 11 -> 4, 4 of 39
  (rgb-strip-controller); deleted items 524, 523 -> 0, 0 and 55, 55 -> 0, 0; no T0 or T1 failure. G = .013262 of mean T2
  (.007401 + .005861; the line fixed beforehand was .010; place-v2's floor is .005). My recount:
  runs/lead/review-064746/check.py (lowest pairing over every stored 300 s sample of the pin: .011669).
- It changes nothing in this request's text, checks or options. It adds to what a yes can lead to: v22 as the pin of the
  placement and search lines needs v22's promotion first (rule A's promote on dev-v2 plus the hidden test's not-worse)
  and then a release that moves the pin.

[lead note, 2026-10-12, PLAN c20261012-080431] The human's answer, written under the lead's question in STATUS.md (commit a74bc93, 2026-10-12 06:49): "Yes: the Referee may release the comparison change as written (letter A), as a comparison-only evaluator release." The status line above is left as it was (the human's tool sets it). Order: the two Verify steps come after the hidden test of pcb-ne85 has ended (this request: only once no hidden-test job is running). `git apply --check` of the patch (sha256 c8a6f506...) exits 0 at d12108c, with the h2 content in the tree.

[referee note, 2026-10-13, about 05:21; the first step was tried and taken back; no answer needed]
In plain words: today I put the accepted change into the scoring code, ran the three checks this request promises,
and took the change out again, because one of the three did not pass. Nothing is released, nothing was scored, and
the scoring code is byte for byte what it was before (checked). The two checks of the scoring code itself passed
with the change in place: all 337 of its tests, and all 21 deliberately broken boards were flagged while none of
the 7 sound control boards was. The third check, the tests of my own scoreboard tools, failed in 30 of 488 tests.
As far as their output shows, none of the 30 says the change is wrong. 28 belong to one verdict tool that refuses
to work while the scoring code holds edits that are not yet committed, which is true in any step that applies a
change; 1 belongs to a tool built to stop at the next release until I rule which scoring code it accepts; 1 pins
the old behaviour of the very comparison this change corrects. This request says "a failure means no release", so I
released nothing. The lead now decides how the step is ordered; the change itself is untouched and still applies
cleanly. No answer needed.
Detail: patch sha256 c8a6f506... equal to this request's; with the patch in, eval/tests 337 passed, canary gate 21
of 21 flagged with 0 false positives, scoreboard tests 30 failed (1 in test_decide_place_v1_e7.py, 28 in
test_verdict_v23_e7.py, 1 in test_rule_a_null_v21_e7.py); `git apply -R` done, eval/ and scoreboard/ equal HEAD
41642c3 again and the scoreboard tests pass as before (488 tests, 1 known skip). My ruling before the apply and the
full account: runs/referee/pcb-sy38/ruling-step1.md and comms/handoffs/referee/2026-10-13-pcb-sy38-step1.md.
decision: accepted by the human on 2026-10-12

## Recorded (Referee, 2026-10-13 07:49 PDT, task pcb-sy38)

No answer needed. The change you accepted (the corrected promotion comparison, the rule that decides whether a new
version may replace the champion) is in the scoring code and is now fully recorded: it stands in the list of scorer
releases under the name g1, its own check passed, and the two tools of mine that decide whether a run counts accept
the changed files. Nothing was routed, no version was judged, no hidden-test run was used and nothing is promoted.
Next comes the verdict on the search version on the second placement set, in a later step of mine, once the lead has
said at its review that runs and verdicts count again.

- The line in eval/RELEASES (the list of scorer releases), written 2026-10-13 07:01:06: `g1
  4507179149f0fdb694b1ce31372bb46d7f0e6e22 650972225a3dbd87ae39317f3a193bd1c556add1
  comms/rfc/2026-10-11-promote-comparison-release.md`. 4507179149f0fdb694b1ce31372bb46d7f0e6e22 is the commit that put
  the accepted patch into the scoring code; 650972225a3dbd87ae39317f3a193bd1c556add1 is your commit that set this
  request to accepted. eval/VERSION stays e7.
- The release check (this request's Verify 2), run from the scoring code exactly as committed: PASS. All 8 figures of
  the request's table came out again, the 18 lines byte for byte, and a deliberately broken copy of the rule was
  caught.
- The guard of the second placement set (scoreboard/tools/place_v2_tree_rule.py) accepts the release's four files,
  each only with the content it has at the release commit. It reads the committed code as ok, and the recorded commits
  of the stored runs that count today (14, 14 distinct) all read ok and exactly as before the change (14 of 14 with
  the same fields).
- The guard of my reading tool for the first placement set (scoreboard/tools/decide_place_v1_e7.py, its rule R7,
  amendment 3) accepts them the same way. The tool still computes with the comparison as it was before this release
  and gives its published report again, but for the block that describes the tree. The test that was red on purpose
  since the release commit is green.
- Tests at the end: scoreboard 509 tests, 0 failed, 1 skipped
  (scoreboard/tests/test_champion_run.py::test_live_champion_results_rebuild[dev-v1]); eval 337 tests, 0 failed.
- Stays stopped on purpose: my closed tools for the router suites' published readings do not run in the main tree,
  because their rules name the files that may differ and the release's are not among them
  (scoreboard/tools/compose_e7.py, scoreboard/tools/rows_e7.py, scoreboard/tools/verdict_v23_e7.py; and through the
  tools they call: scoreboard/tools/rule_a_null_v21_e7.py, scoreboard/tools/verdict_v22_e7.py). They are the record of
  the comparison as it was. Router-suite runs are scored from a separate copy of the repository at the earlier
  release, which this release does not touch. A tool that reads those suites with the new comparison is ordered with
  the next such verdict, not now. This list was read from the tools' text, not run.
- Not done here, by the lead's ruling: one sentence in scoreboard/tools/place_v2_version_run.py is reworded, with a
  test, before the first run of the second placement set from a tree with this release.
- The full record: scoreboard/reports/2026-10-13-g1-release.md (sections 1 to 5). My rulings of this step, for the
  lead to overrule: runs/referee/pcb-sy38/ruling-step2.md section 7.
