title: dev-v1 is saturated: §6 condition 3 cannot credit wins on 1-3 boards, and the hard boards are only on smoke
author: lead
status: accepted
problem:
- v15 vs champion v13 on dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v15.md) came back inconclusive.
  The only failed condition was 3_improves. v15 wins on T2 on 3 boards (synth-L2-1, pi-interface .1->.6,
  xy-limit .875->1.0) and loses no board on T0-T3. Its only losses are T5 runtime on 58 boards (+0.43 s/board).
- With k strict wins, 0 losses and n = 97 boards, the bootstrap lower bound is exactly 0 whenever
  (1-k/97)^97 >= .025, that is for k <= 3 (pcb-p23). dev-v1 is close to saturated: clean 94/97, mean T2 .9937. So a
  clean fix to 1-3 boards can never promote.
- The boards with headroom are only on smoke (video T2 .595, kit-dev-coldfire, interf_u). Smoke can only reject,
  and only dev can promote (PROTOCOL §6). The builder's current work (pcb-0s5, video) therefore cannot change the
  champion, whatever it achieves.
proposal (the human picks A, B or both):
- A. Decision rule change, score-neutral (per-board metrics unchanged). In eval/compare.py decide(), after the
  per-board loop:
      t03 = [by_tier.get(t, {"win": 0, "loss": 0}) for t in ("T0", "T1", "T2", "T3")]
      dominates = sum(t["loss"] for t in t03) == 0 and sum(t["win"] for t in t03) >= 1
      "3_improves": better or dominates or (tied_t0_t3 and wlt["win"] > wlt["loss"]),
  PROTOCOL §6 condition 3 gets: "or A loses no board on T0..T3 and wins at least one board on T0..T3". Conditions
  1, 2, 4 and 5 and the smoke non-reject step stay as they are. The human decides whether this is e2.1 or e3, and
  which release commit.
- B. Measurement: build suite dev-v2 = dev-v1 plus the hard real boards (KiCad demo and GitHub boards that are
  family-disjoint from smoke and test), so that dev has headroom again. If approved, the lead plans builder data
  and referee manifest beads; the new suite needs a frozen manifest and fresh baselines.
expected effect: A: v15 would promote over v13 on dev (3 T0-T3 wins, 0 losses), then smoke checks it. Small
  robust fixes count again. B: promotions are decided on the boards where completion is still low. No token cost
  beyond one referee rescore (A) or about 3-4 beads (B).
risk: A: one board with a T2 gain just over .005 could promote a noisy candidate, for example on a board that
  reaches FR job_timeout, where single-seed results vary. Mitigation: require >= 2 T0-T3 wins, or add a second seed
  on the winning boards only. B: GitHub boards have low yield (most fail import/DRC).
verify: A: rerun compare on the stored v15 and v13 dev-v1 rows. The decision becomes promote, and the other
  stored e2 decisions do not change. Add a unit test for the k = 3 case. B: on dev-v2, FR and
  champion mean T2 stay below .97.
rollback: A: revert the compare.py line and the §6 sentence (git revert of the release commit); champions.json
  goes back to the previous champion_run. B: drop the dev-v2 manifest; dev-v1 stays frozen.
decision: accepted by the human on 2026-10-08
