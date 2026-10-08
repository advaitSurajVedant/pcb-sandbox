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
