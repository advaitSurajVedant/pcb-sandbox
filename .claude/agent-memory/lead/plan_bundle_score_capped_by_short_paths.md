---
name: plan-bundle-score-capped-by-short-paths
description: Absolute bundle score (designer side-by-side mm kept) is capped when our bundle wires are shorter than the designer's (E213 karabas 0.44x → cap ~0.45); judge own-length share too
metadata:
  type: feedback
---
The 8.5 bundle score = our kept side-by-side mm / the designer's kept mm. On guided-only karabas (E213) our bundle wires were direct, 1690 vs 3862 mm (J5-RN4 31 vs 278 mm), so even 100% kept scores ~0.45; a 0.6 bar was unreachable by construction.

**Why:** set E213's P1 bar at 0.6 without checking the length ratio; the builder's summary had len_ratio 0.44 all along.

**How to apply:** when a bundle bar is on the absolute score, read len_ratio first; add "share of OUR laid bundle length kept" (designer's share, karabas 0.56) as a bar beside it (E214: ≥0.45 own share, ≥0.30 score). Also: lane-as-cost weight 1→20 never pulled wires in (too_far flat) — ribbon-by-construction for the middle ([[plan-failed-stage-swap-in-proven-layer]]).
