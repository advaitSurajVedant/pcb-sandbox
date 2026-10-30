---
name: plan-accept-test-ignored-measure-then-ceiling
description: E225 A2 accept-or-restore checked opens/DRC but not the bet's measure, so kept bundles lost length (2803 < 3082 mm); after 5+ failed ways of laying our own bundles, run a designer-copper ceiling test (E227) before another core build
metadata:
  type: feedback
---
An accept-or-restore step must accept only when the bet's own measure rises (here side-by-side mm), not just "opens and DRC not up": E225 A2 kept 6 of 41 bundles, all boards clean, yet length fell 3082 -> 2803 mm (Control_20Board 996 -> 785 with 1 kept) because the Freerouting clean-up re-routed neighbours.
**Why:** a keep label that ignores the measure also made the learning try on top of it (E226) worthless; stopped before step 1.
**How to apply:** in any accept/restore or keep/drop spec, write the measure into the accept rule. When our own plan-and-lay has failed 5+ ways (E209/E216/E220/E223/E225), test the hand-off with the designer's exact copper (E227: FIX/FREE arms on karabas-nano, P8000) before building another plan; GO -> work on plan quality, NO-GO -> change the order (singles first / unfixed ribbons). See [[plan-prelaid-lost-fifth-time-bundle-after-route]].
