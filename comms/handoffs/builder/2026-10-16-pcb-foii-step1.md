# Handoff pcb-foii step 1 (task stays in progress)
Done: PART 1 (runs/builder/grouping-model/step4/part1.md): Freerouting exits ok in 33 of 33 stored v34 runs of the 11 large boards; it runs to its ~255 s cap and ends with opens, not killed.
Built opt-in `--fr-bundle-first` (router/fr_keepout/netorder.py, `BUNDLE_FIRST` off by default in __main__.py), tests/test_fr_bundle_first.py green with test_bundle_order.
PART 2 order test (part2.md, scripts/foii_part2.py, foii_opens.py): mppt OFF = ON = 1 open (7 nets moved); dropbot 28 = 28 but it has 0 predicted bundles, so its DSN is unchanged. Order is inert; ses files differ by Freerouting noise alone.
Next: build staged routing (bundle nets alone first with a third of the time, their wires fixed in the second DSN), test on mppt (dropbot cannot move). If equal, close without PART 3, no version (informational only; nothing registered).
