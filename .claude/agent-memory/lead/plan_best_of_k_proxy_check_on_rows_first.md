---
name: plan-best-of-k-proxy-check-on-rows-first
description: Best-of-K plan pick by laid mm failed (E369 s1 headstage -7%); E365's 84 rows already showed rho(laid,kept) .33-.82 — check the pick proxy on existing rows before building
metadata:
  type: feedback
---
Before speccing a best-of-K pick, rank-correlate the proposed router-known score against the label on rows we already have.
**Why:** E369 step 1 built a laid-mm pick and ran 3 boards (Teensy +13%, d20 0, headstage -7%); E365's 84 rows, readable at that PLAN, showed laid-mm picks the default on Aleste and karabas (variants +31%/+29%) — one step lost.
**How to apply:** at PLAN, run a 10-line script over rows.jsonl: pick-by-proxy kept vs default vs oracle per board; spec only a proxy that wins there. Next proxy tried: own side-by-side mm of bundle siblings (E369 s3). See [[plan-candidate-set-oracle-cap]].
