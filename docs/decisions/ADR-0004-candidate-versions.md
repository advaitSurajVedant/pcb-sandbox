# ADR-0004: candidate versions in pending/evaluated lists (lead decision, 2026-10-07; closes pcb-61l)
Problem: registry/pending.txt and scoreboard/evaluated.txt held plain ids, so fr-keepout v1, v3 and v4 looked
identical and the set difference said nothing was left to score. No tool parses either file (checked tools/,
eval/), so this is a convention between roles. Nothing human-owned changes.
- Candidate spec (router/candidates/<id>.json) carries `"version": N` (an integer). The builder bumps N in the
  same step as any router change it queues. Existing specs get the field at their next change (fr-keepout -> 5).
- pending.txt line: `<id>@v<N>`. evaluated.txt line: `<id>@v<N> <router commit>`, where the commit is the one
  the referee pinned with check_router_pin. To find the work left, compare the first column only.
- The referee pins router/ to the newest commit whose spec has version N. The builder can't know that commit
  while it works, because the driver commits after the step. Specs without the field (v4 and earlier) are
  pinned by a commit named in their bead (v4 = 60a3d61).
- Old plain lines are rewritten as fr-keepout@v1 b0a0669 and fr-keepout@v3 b66262d (scored), plus
  fr-keepout@v4 in pending.
- Follow-ups: registry/SCHEMA.md (builder) and the score_release.py output (pcb-o7f) adopt this now. The
  eval/PROTOCOL.md §8 sentence ("the id is appended") is updated in the next evaluator release RFC after e2.

## Amendment 2026-10-13 (lead decision, PLAN c20261013-210153; closes the [decide] of STATUS Risks point (h))
Problem: the two lists stopped following the work when the placement and search lines began (2026-10-10).
pending.txt kept placement@v1, placement@v2, placement@v3, and the place-suite scoring tools leave evaluated.txt
alone on purpose, so 'pending minus evaluated' named three replaced versions as the work left; the Referee's
standing brief takes that difference up when it has no task. No tool under eval/ or scoreboard/tools, no test
and not the release runbook reads pending.txt (searched at this PLAN); no number depends on either list.
- Scope: both lists record ROUTER candidates only (an id with a spec under router/candidates/, written
  `<id>@v<N>`) and their dev-suite scoring. Placement and search versions (placement-v<N>, joint-search-v<N>)
  get no line in either list; each is scored by a scoring task, and their record is comms/plans/methods.md and
  scoreboard/reports/.
- Clean-up: placement@v1, placement@v2, placement@v3 leave pending.txt (builder, pcb-idhp). evaluated.txt is not
  edited: it holds only versions the Referee scored on a dev suite.
- A router candidate that may be scored under a later evaluator release only (today fr-keepout@v24 and
  fr-keepout@v25: release e8, pcb-6ewk) is appended to pending.txt in the step of the PLAN that opens its
  scoring task, not at registration, so that the brief's fallback cannot score it under the wrong release.
Nothing human-owned changes.
