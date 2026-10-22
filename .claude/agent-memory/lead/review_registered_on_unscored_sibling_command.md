---
name: review-registered-on-unscored-sibling-command
description: REVIEW when a builder registers a candidate on an unscored sibling version's command instead of the specced base (tidy-small-v1 = v40 cmd + via pass, specced on v37) - which candidate the pre-created screen runs and against which bar
metadata:
  type: feedback
---
Builder registered fr-keepout@v41 = tidy-small-v1 on v40's command (pour + retry, screen still running), while the spec and its PART A evidence used v37's command (pcb-48oi, REVIEW c20261022-082316-c1).

Rule: don't void it and don't re-spec the whole step. Pre-rule in the screen bead (append-notes) before any row:
- sibling GAINS (confirmed, best at word time) -> screen the candidate as registered; bar = the sibling's 3 runs; losses where the switch did not act = sibling's code = spread.
- sibling NO GAIN -> the registered one is not screened ("not screened: superseded by <id>" in evaluated.txt); the builder registers a base-correct copy (v42 = base command + the switch) as PART 0 of its next step (~10 min, same inertness test on the base path).

**Why:** the excuse clause "a loss where the switch skipped = the base's own code = spread" is only true if the registered command IS the base; on a sibling's command those boards run unscored levers.

**How to apply:** at REVIEW, diff the registered command (registry/pending.txt + run card config) against the spec's named base before the screen bead's WHEN fires. Combining the new version's runs with the sibling's confirm is unsafe when the switch acts on a sibling's carrier board (hm-mod-rpi-rtc is small). Related: [[plan-superset-version-screen-replaces-parent-confirm]].
