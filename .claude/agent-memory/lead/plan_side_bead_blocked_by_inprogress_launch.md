---
name: plan-side-bead-blocked-by-inprogress-launch
description: A "while the job runs" bead with a blocks-dep on the launch bead stays unclaimable while launch is in_progress (E580 pcb-55q16) → drop dep, reopen launch bead, rewrite it as "read, don't relaunch", defer to a future ISO Z
metadata:
  type: feedback
---
A side bead meant to run while a job runs must not depend on the launch bead: the builder leaves the launch bead
in_progress until the read, so the side bead never goes ready and the builder queue is empty (E580 12-06: 55q16 blocked).
Seen: `bd defer --until 2026-12-06T05:50:00Z` stored nothing (that time was local written as Z, already past: UTC was
09:22); `bd update --status open` then `bd update --defer 2026-12-06T13:50:00Z` (future) stored it. Local = UTC-8.

**Why:** a whole builder step can be lost to an empty queue while the machine is busy; a reopened bead titled
"Launch ..." may get relaunched by a builder who only reads the description.
**How to apply:** after a launch: `bd dep remove <side> <launch>`; rewrite the launch bead's title+description (not
notes) as "read run N (launched, id, out dir), do not relaunch"; `bd update <launch> --status open --defer <future ISO Z>`;
confirm `bd show` has defer_until and `bd ready -l role:builder` lists only the side bead. See [[plan-builder-idles-on-running-smoke]].
