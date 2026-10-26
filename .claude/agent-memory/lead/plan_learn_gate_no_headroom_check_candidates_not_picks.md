---
name: plan-learn-gate-no-headroom-check-candidates-not-picks
description: Learn exp's headroom gate failed (E120 2% of picks) but its env showed the finisher had NO candidate for 32% of designer-proven conns → stop, next learn exp densifies episodes + replays designer path by rule
metadata:
  type: feedback
---
E120 (restore-net value model) gate: shortest legal pick beaten on 3 of 151 (2%, bar 10%), partial score saturated (0.9875 with 16/160 open: "live" counts as done). The real signal was elsewhere: 199 of 623 removed (designer-routed) connections got no legal candidate.

**Why:** fifth learn try where ranking had nothing to rank (E064 order 1/20, E084 via spots 7/207, E120 2%); candidates or rules, not the pick, are the limit.

**How to apply:** when a learn gate misses, stop it the same PLAN, keep D003/D006/D009 carried by a new learn exp whose step 1 (a) changes the episode density/label (window removal, laid-only label) and (b) replays the designer's own path through our legality check, counting pass (search miss) vs fail by rule (rules refuse). A second miss → next fix is the finisher's search or rules, not a model. Long lab.py/bd args → runs/lead/*.py subprocess scripts (e122_new.py, relink_e122.py). See [[plan-learn-use-fails-at-reach-change-signal-restore-env]].
