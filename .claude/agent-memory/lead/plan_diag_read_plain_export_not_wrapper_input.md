---
name: plan-diag-read-plain-export-not-wrapper-input
description: Diag ruled out DSN causes from a plain pcbnew export, not the DSN our wrapper hands Freerouting (E577 epapercard 0 B.Cu copper) -> capture the tool's real input first
metadata:
  type: feedback
---
A "DSN fine -> FR-CHOICE" call read runs/e577/epc.dsn, a plain pcbnew export. router/fr_keepout adds keepouts for netless copper and retypes layers before Freerouting, so the real input was never read (E577 step 2, 2026-12-05).
**Why:** a call that blames the external tool must be made on what the tool actually received.
**How to apply:** in diag specs on Freerouting behaviour, step 1 = save the wrapper's DSN (and FR log) from the run itself, diff v plain export; only then OUTLINE/FR-CHOICE. Related [[plan-builder-code-claim-check-version-map]].
