---
name: freerouting-kicad-roundtrip
description: Verified Freerouting 2.4.1 + KiCad 9.0.8 pcbnew round-trip behaviour (resave drops fields, job_timeout needs grace, SES import moves footprints and randomizes uuids, teardrop zones, large-board run times) that shapes suites, baselines and budgets
metadata:
  type: project
---
Verified 2026-10-07 (details in eval/README.md "Suites" and "Baselines"):
- pcbnew SaveBoard of a raw demo drops `pcbplotparams/plotinvisibletext` and hidden `${REFERENCE}` texts
  (StickHub logos): integrity T0 fails for any router saving through pcbnew. Suite cases are therefore a
  KiCad resave of the source (eval/suites/build.py), done in a writable temp copy (else no .kicad_pro).
- Freerouting `--router.job_timeout=HH:MM:SS` works (parsed to ISO PT..H..M..S), checked during fanout and
  between autoroute passes (not inside one: video pass 767 s), then it saves the SES: 60 s -> exit at 70 s on
  kit-dev. A 3 s grace before a hard kill lost the whole session.
- KiCad SES import re-applies the session's placement, rounded to the DSN's 0.1 um: off-grid footprints move
  (StickHub, 30 nm) and T0 fails. The adapter restores footprint position/orientation after import.
- Shared footprint uuids (KiCad 4 boards: all-zero or repeated) broke that restore: it was keyed by uuid and put
  every footprint of a uuid on the last one's place. The builder read it as "T0 fails dup-uuid boards"; T0 was
  right (real moves). Fixed in e5 by list-position restore (pcb-60c). When one board class fails T0 for every
  router, suspect the shared adapter (eval/kicad_py.py, which fr-keepout imports) before the T0 rule.
- KiCad 9 teardrops are zones with (attr (teardrop ...)); a stripped board keeps them unless removed: they
  leak the reference routing and become Freerouting planes. Suite inputs strip them (eval/suites/build.py).
- KiCad SES import assigns random uuids/order: identical Freerouting runs differ in bytes. Copper is NOT
  always identical even when Freerouting finishes well before its timeout: stickhub (52 s) differed by 2
  segments (516 vs 514, same rounded wl and vias) -> T3 81 vs 79. Clean-pass set and flags reproduced;
  never claim exact T3 reproducibility for Freerouting. Re-seen 2026-10-09 (pcb-60c): 3 stickhub runs, 3
  copper variants (4 segments), same FR score. Before blaming a flag for a copper diff, check this first:
  one control run that matches proves nothing.
- `--router.fanout.timeout=HH:MM:SS` exists in 2.4.1 and 2.5.0 (FanoutSettings.timeoutString, a deadline from
  fanout start); fanout is ON by default in both (10 s/pin/pass, 20 passes). e5 adapter: `--fanout-timeout`
  opt-in, `--fr-version`; 2.5.0 builds in ~/opt/freerouting/candidates/, settings fields via `javap` on the jar.
- pcbnew load adds missing mandatory footprint properties (Value, Datasheet, Description) with RANDOM uuids,
  so a board written by a generator with only "Reference" builds to different hashes every time (all 90
  synth-planted-v0 boards, pcb-lp6 -> pcb-rkq). A once-resaved board is a fixed point. Any new suite source:
  build twice and compare hashes (eval/suites/make_dev.py does) before freezing a manifest.
- Uncapped Freerouting (1 thread): interf_u 184 s (0 unrouted, 62 violations), kit-dev 800 s (12 unrouted,
  4 violations), video fanout 401 s + first autoroute pass 767 s, killed at 1275 s with no session.
  At smoke-v1's 300 s/board the big boards are time-limited.
- KiCad's DSN export uses the board's own copper layer names (6 smoke demos: top_layer/bottom_layer, not
  F.Cu/B.Cu). A DSN shape on an unknown layer makes Freerouting fail to load the whole file (NPE), but it still
  exits 0 with no SES (fr-keepout, pcb-yr5/pcb-827). Check freerouting.log for "Couldn't load", not the exit code.

**Why:** these decide whether a baseline number reflects the router or the harness.
**How to apply:** check before changing budgets, the Freerouting adapter, suite builds or the KiCad version;
the per-board budget is still provisional until the human puts one in program.md. See [[kicad-cli-drc-quirks]].
