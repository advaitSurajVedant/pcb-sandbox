# ADR-0006: condition 3 credits T0..T3 dominance; dev-v2 later (accepted 2026-10-08, release pending)
Source: bead pcb-dsb (RFC "dev-v1 saturation, condition 3"), accepted by the human 2026-10-08 (commit 73518d8).
The human accepted without picking A or B, so the lead reads it as "both, as proposed", A first.
- A (decision rule): PROTOCOL §6 condition 3 also passes when A loses no board on T0..T3 and wins at least one
  board on T0..T3. Per-board metrics, tiers and conditions 1, 2, 4, 5 are unchanged; smoke still cannot promote.
  Threshold as proposed: >= 1 win (the RFC's ">= 2 wins" mitigation was not adopted).
- A is an eval/ change, so it needs a new evaluator release: the referee writes it (bead pcb-alb), then the
  lead asks the human by RFC for the name (e3 proposed), the approved tree, and whether stored e2 rows stay
  comparable (per-board results are identical). Until then e2 (e31730f) stays in force and decisions use the
  old rule; scoring under e2 must use the e2 release worktree once HEAD eval/ drifts.
- B (dev-v2 = dev-v1 + hard real boards, family-disjoint from smoke and test): planned after A is released.
  It needs builder data beads, a frozen manifest, fresh baselines and its own release.
- Expected first effect: fr-keepout v15 (3 T2 wins, 0 T0..T3 losses vs v13 on dev-v1) promotes.
