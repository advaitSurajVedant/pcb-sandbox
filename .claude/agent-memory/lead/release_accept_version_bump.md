---
name: release-accept-version-bump
description: PLAN that finds "human: request accepted (eval/VERSION = eN)" on an options request whose default keeps the old release — what the dashboard did, what stops counting, what to ask and what the roles do meanwhile
metadata:
  type: feedback
---

When a release request is accepted, compare the new eval/VERSION with the request's DEFAULT for the release's name
before planning any release step. If they disagree, ask the letter; plan nothing that depends on the name.

**Why:** on 2026-10-10 16:30 the human answered the place-v1 request with a bare "accepted" (= every default, 6A:
evaluator stays e6, scorer p1) and the dashboard's approval set eval/VERSION to e7. The dashboard offers and writes
the highest eN a request names whenever the text mentions eval/VERSION (tools/pcb release_in, lines 2015-2024;
written at 1953), and e7 stood only inside the non-default options 6B and 6C. The file alone did not say the human
chose B or C, and B against C was about 7 hours of re-runs.

**How to apply:**
- Writing or reviewing a request that mentions eval/VERSION: a higher eN may appear only where the default wants
  that release (say "a new evaluator name" in the other options). Check with
  `grep -oE '\be[0-9]+\b' <file> | sort -u` before the handoff.
- VERSION ahead of RELEASES: eval/baselines/publish.py lines 52-53 give "informational (evaluator differs from
  eval/VERSION)" for every run labelled with the old release when the main tree is the root; tools with
  --eval-root read the release tree instead. So: no bar, no champions.json, no release commit, nothing new under
  Results as counting, until the letter.
- The question is a short request of my own with ONE proposal for a bare accept (the request's default and the
  implementer's reason), the other letters under "if you want otherwise, answer", and what each costs in hours.
  State which earlier options I take as accepted. No bead names the request file (STATUS Next does).
- Referee step meanwhile: readings of stored rows that hold under every letter, in a NEW one-step bead with a
  clean spec (not a note at the end of a 12k-char notes field), plus "print the status string and list which
  tools read which file", appended by the Referee as a marked note to my request. The bead whose next step builds
  the bar: note, status open, bd defer.
- A snoozed bead can wake during the PLAN (pcb-eur at 16:32): run bd ready again before choosing the referee
  step, and snooze what cannot run now.
- No builder task is still right when both lines wait on Referee rows. See [[wait-cycle-tasks]],
  [[review-release-request]], [[hidden-test-planning]].
