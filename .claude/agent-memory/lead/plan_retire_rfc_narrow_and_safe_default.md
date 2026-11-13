---
name: plan-retire-rfc-narrow-and-safe-default
description: Builder-drafted RFC to retire the main line (E520) had default "no answer = retire"; lead narrowed what is refuted and made the silence default conservative
metadata:
  type: project
---
E520 (11-13): locked designer bus copper on karabas 55 -> 104 opens (other nets 44 -> 104). Builder drafted an RFC "retire bus-first, with no answer A = retire".

Rule: when a main bet's shape fails, the RFC must (1) name exactly what is refuted (here: fixing bundle copper before FR routes the rest, E520/E517/E227), not "bundles", since the owner's bundle directives D002/D003/D008/D013/D014 stay open; (2) on silence, stop only the failed shape and start no new core, never rewrite program.md Direction by default.
**Why:** Direction is owner-owned; a silence default that retires it quietly rewrites it and reads as ignoring the directives (D005 asks for responsiveness).
**How to apply:** take over builder RFCs as lead, add a "Lead" section; keep the main slot for an offline diagnose (E525 never-laid trace) that feeds the next core shape. See [[plan-main-bet-ended-diag-before-strategy]].
