---
name: plan-rig-go-confirm-alone-before-version
description: A same-job GO from a slowed rig (E511 S 41 v plain 51, all runs clock-bound) is confirmed by plain+arm each run alone before any version; shorts column first
metadata:
  type: project
---
E511 (11-12): first core GO in 24 tries, but rig plain sat at 51 v champion 33-36 (6 at once, FR 1.8x slower, E514 CLOCK).
Plan: read table with shorts/DRC FIRST (a short voids that seed's opens), then one job `--jobs 1` plain then arm alone,
own --out dir (launcher OUT is fixed, would overwrite), branches pre-registered (plain-alone in champion band -> load;
arm <= plain-7 -> version bead; within 3 -> clock artifact, stop). Other jobs wait.
**Why:** a rig-relative gain under clock pressure may vanish at full speed; earlier cross-job calls misled (E502, E509).
**How to apply:** any GO from a multi-run launcher whose plain is off the champion band. Related [[plan-rig-runs-hit-clock-check-load]].
