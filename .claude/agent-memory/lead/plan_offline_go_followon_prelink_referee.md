---
name: plan-offline-go-followon-prelink-referee
description: Learn exp offline GO at full budget after 2 extensions (E228) → stop w/ lesson, follow-on version exp (E233) + referee bead pre-linked to the build bead
metadata:
  type: feedback
---
When a learn experiment reaches an informational GO at its budget limit after two extensions (E228: PSLab 27→12, 120ch 25→16, one run each), stop it with the numbers and open a follow-on whose step 1 builds the stage into router/ and registers a version; create the Referee's score bead in the same PLAN and `bd dep add <referee> <build>` so it becomes ready as soon as the build closes.
**Why:** a third extension is not allowed, and waiting a PLAN to make the Referee bead costs a cycle; the Referee slot was free while the builder slot was held by the main bet's job.
**How to apply:** spec the build step as no-job (foreground test on saved boards + a time table per unclean board vs its budget), since big boards (Aleste) may have no time left for a second route; plan a seeded re-route as step 3 if they don't fit. See [[plan-stage-replay-go-check-full-route-time-left]].
