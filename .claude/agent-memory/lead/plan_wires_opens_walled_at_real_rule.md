---
name: plan-wires-opens-walled-at-real-rule
description: E267 negotiated window 0/26; autopsy "wires" opens after the finisher have no path even with every blocker lifted -> stop post-route rip/negotiate finishers; fix before/during route
metadata:
  type: project
---
After own-finisher v1 (128 opens), the autopsy's "wires" opens are mostly walled by pads/geometry at the real rule: in E267 (10-31) 13 of 26 windows had no path for the target in round 1 even with every blocker lifted; 8 windows would lift 19-66 opens; 0/26 legal. Fourth post-route finisher lift test to fail (E259, E262, E265, E267).

**Why:** the autopsy blames wires at a looser gap than the board's real rule (see [[plan-autopsy-path-optimistic-real-rule-negotiate]]).

**How to apply:** no more post-route rip-up/negotiation finishers for D012; the only legal leftovers are E265's 6 (E269 folds them in). Real gains must come from the route/plan stage (main bet, E268 classes).
