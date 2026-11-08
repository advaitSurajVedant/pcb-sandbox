---
name: plan-topn-diag-sum-vs-target-gap
description: Before acting on a top-N bundle diagnose, sum its gaps against the target gap (E460 top 5 sets ~1240 of 5806 mm) — the bulk may lie elsewhere
metadata:
  type: feedback
---
A diagnose on the top-N gap items can be fully answered and still miss most of the target: E460's 5 biggest Aleste gap sets held ~1240 mm (top-10 rows at most 2246, chain rows double count) of the 5806 mm gap. The builder's suggested next steps (hunt the filter dropping 19 lay nets, PCB_STAGES rerun) chased the top sets only.

**Why:** two cycles (E460 s1, s2) went to sets worth ~20% of the gap; the bulk sits on many smaller, planned bundle pairs (E438's 4864 mm).

**How to apply:** when a diagnose names top-N items, add up their gap vs the target number before planning the next step; if under ~50%, the next diagnose partitions the WHOLE gap (E461: by plan coverage both/one/none). Also spec a key check first (names/board keys broke E460 s1). See [[plan-diag-contradicts-earlier-lesson-recheck-key]].
