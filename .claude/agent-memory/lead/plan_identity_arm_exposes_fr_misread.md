---
name: plan-identity-arm-exposes-fr-misread
description: E391 identity arm (nothing lifted) still started FR with 12-44 opens; window harness failures since E385 trace to FR misreading handed copper, not the clip edge
metadata:
  type: project
---
E391 s1 (11-05): clipped window with nothing lifted → FR start 12-44 unrouted, 61 new marks (pin 34), clean 1/12; the "keep cut nets connected" arm was worse (177). Same root as E385 s5 (T-joints, zero-length stubs, big nets; whole-board FR start 111 vs KiCad on Aleste).
**Why:** four window exps (E385, E387, E390, E391) fixed clip-edge geometry while the false opens came from FR's read of any copper we hand it; core trunk handoffs (E216/E322/E329) share it.
**How to apply:** for any FR handoff, the identity arm (hand over, change nothing) must show start 0 before testing a change; fix the copper normalizer once in router/ and reuse it (E391 s2, E392). Related: [[plan-window-blocker-is-fr-dsn-read]], [[plan_fixed_copper_lesson_repeated_e216_e322]].

Update 11-07 (E402 s1): whole-board "identity" through clip_dsn still FR start 7/117/30/131 vs KiCad 2/10/14/36. clip_dsn is not identity: it runs strip keepouts, power_layers_to_signal, route->protect, clamp, edge inflate, rules, net-name regex, keep_nets, snap. Third untouched-board misread (E385 s4, E391, E402) and none compared the raw pcbnew export on the same file.
**How to apply (added):** before chasing copper features, bisect: raw ExportSpecctraDSN first, then each transform one at a time (E402 s2).

Update 11-07 (E402 s2): bisect answered: raw pcbnew/kicad-cli export already FR start 43/159 vs KiCad 2/10; 9 transforms 0 effect; snap 7/117. Builder's end list (5 Nunchuk) was end-of-run, not start list.
**How to apply (added):** before a 4th snap extension (E393/E394/E396 already), run the designer-board raw-export control (E404): high count there = FR's read of KiCad exports (zone fills?), so the harness zero must be FR's read of the untouched board, not KiCad's count.
