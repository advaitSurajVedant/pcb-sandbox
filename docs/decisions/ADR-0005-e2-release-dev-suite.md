# ADR-0005: evaluator e2 = e1 + dev suite dev-v1 + zone refill op (accepted 2026-10-08)
Source: comms/rfc/2026-10-07-evaluator-e2-dev-suite.md, accepted by the human (commit ec94c66, eval/VERSION = e2).
- e2 = the eval/ tree of ec94c66 plus score-neutral release edits (bead pcb-ahp). Tiers, metrics.POLICY, compare
  and decide are unchanged, so e1 smoke numbers keep their meaning; new runs count only under the e2 release tree.
- dev-v1 (eval/suites/dev.json, sha256 47165fa1...): 97 boards = synth-planted-v0 90 (L0/L1/L2 30 each) + 7
  GitHub boards; 300 s/board, same as smoke-v1. Only a dev suite can promote (PROTOCOL §6).
- RFC questions 1 and 2 got no explicit answer, so the lead reads the acceptance as "ship as proposed":
  1. Synthetic-heavy dev is accepted for e2. Reports add an informational synth vs GitHub split; no
     GitHub-only interval (that would change decide).
  2. Sources stay git-ignored under data/boards/<id>/ and fail closed on hash. No frozen copies under
     eval/suites/ (that changes dev.json, so it would be e3). Guard instead: the builder never writes to
     data/boards/<id>/ for a dev-v1 id; generator changes write new ids; the referee keeps a restore copy in
     runs/referee/dev-v1-sources/.
- Champion for dev under e2: null-router. Freerouting 2.4.1 is the reference baseline.
