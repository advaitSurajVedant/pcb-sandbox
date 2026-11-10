---
name: plan-gate-on-subcause-vs-version-check
description: E501 s1 missed a via-cause gate (4/6/4<6) but total opens fell ~25%; finisher left out of champion only for "no extra clean board" — ask why a known-gain stage is absent before stopping
metadata:
  type: feedback
---
A step gate on one cause (via opens kept >= 6) can miss while the version's own pre-registered check (total opens) clearly passes (E501 s1: Aleste 39->29, 42->30, 36->27, 0 new shorts/DRC).
**Why:** the via gate was a proxy; the finisher (E252/E269 gain verdicts, opens 280->111-128) was dropped from the champion line only because clean count stayed 46, not for harm.
**How to apply:** before stopping on a sub-gate, look up why the stage is absent from the champion (`exp list --all | grep [lever]`, bd search the flag). No recorded harm -> next step = whole-board-set offline check on stored boards (no job), plus a per-open reason split for D012.
