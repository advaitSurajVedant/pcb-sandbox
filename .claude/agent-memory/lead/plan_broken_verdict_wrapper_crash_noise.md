---
name: plan-broken-verdict-wrapper-crash-noise
description: A "broken" confirm (E363 v61) came from our wrapper's exit 2 on a missing FR .ses plus opens inside champion spread; diagnose 1 step before dropping a mechanism
metadata:
  type: project
---
E363 ruled v61 (movable trunks, +6.8k mm side by side on Aleste) broken: 1 Aleste crash, opens 119 vs 106. E379 (1 builder step) found the crash was FR exiting ok with no .ses and our code doing sys.exit(2) (no fallback), and the opens gap 49 vs 44.7 mean inside v57's own 36-55 spread.
**Why:** a mechanism with a real gain nearly got dropped for a wrapper bug and run noise.
**How to apply:** on a broken/no verdict with a clear gain on the target measure, spend one diagnose step on the crash line and per-run spread before stopping the line; fix as a bugfix version (E380 v63). See [[plan-single-run-bar-inside-champion-spread]].
