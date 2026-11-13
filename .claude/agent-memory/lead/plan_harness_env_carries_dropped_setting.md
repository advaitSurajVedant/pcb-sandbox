---
name: plan-harness-env-carries-dropped-setting
description: Builder launch env kept a setting the version dropped (E527: scoped necks in make_env, v69 none) so all harness numbers were version+X; the accidental combo became E528
metadata:
  type: project
---
E527 (11-13): builder harness ExG 3-4 opens v Referee v69 11-12. Cause: router/e513_launch.py make_env sets
PCB_NECK_WALLED=scoped (v67 setting), inherited by e524/e526; v69 has no necks. Every E513/E524 ExG number was v69+necks.
The accidental combination (rings+necks) was never Referee-scored → E528 (offline DRC + FR-exit pre-check, then v70).

**Why:** a launcher copied from an older version's env silently adds settings; harness-vs-Referee gaps of 3x are env, not noise.
**How to apply:** when a harness number differs from the Referee's on the same version, first diff env flags of the
launcher v the version map. A gain found by accident still needs a legality pre-check (E413 necks: pwm DRC never compared,
srambo_1 lost) and a loss-based gate, not the verdict word. Related [[plan-base-gate-on-verdict-word]].
