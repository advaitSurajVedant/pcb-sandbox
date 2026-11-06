---
name: plan-fr-pad-centre-snap
description: E393 root cause of FR false opens on handed copper - wire ends 0.3-6 um off pad centre; snap fixes most; check whole boards
metadata:
  type: project
---
Freerouting credits a fixed wire to a pad only if the wire end is exactly on the pad centre; our DSN writer leaves ends 0.3-6 um off (KiCad accepts). Snap within 1 um took clipped windows 13/29/22/42/30 -> 0/1/1/17/10 (E393, 11-05). A second class (pad-to-via / pad-to-pad, suspect doubled stubs) remains.
**Why:** this one cause sat under E385-E392 (window re-route 0/12, karabas trunks 0/23 credited) for 8 experiments.
**How to apply:** any handed-copper experiment first checks FR's 0-pass start count with snap applied; ask whether whole-board runs lose connections the same way (E394 s1 counts it). Related: [[plan-trunk-false-opens-smd-ends]], [[plan-identity-arm-exposes-fr-misread]].
