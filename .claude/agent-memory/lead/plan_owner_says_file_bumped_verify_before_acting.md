---
name: plan-owner-says-file-bumped-verify-before-acting
description: PLAN when the owner's answer says a human-only file (eval/VERSION) now reads X → cat it + git log; if not, undefer the waiting task with a STEP 0 check and a [human] line, never plan as if bumped
metadata:
  type: feedback
---
When an owner answer states a human-only file changed ("the version file now reads e12"), check it first:
`cat eval/VERSION`, `git log --oneline -3 -- eval/VERSION`, and the RFC's status line. In c20261023-124331-c1 the
answer said e12, the file read e11 (last change = the e11 bump; RFC still open).

**Why:** a release-dependent run started on the owner's word would count under neither release (pcb-d90n note), and
the owner decides from what we write, so the mismatch must reach them in plain words.
**How to apply:** undefer the waiting task with a STEP 0 ("reads X: do it; else one note line, re-defer, stop"), reply
under the answer with what you found, add a [human] line (yes = bump; no answer = only that task waits), and keep the
rest of the plan going. Also: two owner answers to one question → the later commit's wording wins (here "(a) ... small
fixes to today's router only" over "(a) ... pause"). Related: [[plan-switch-preroute-plan-pass-on-all-starters-first]],
retry-after-route form = inert on champion-clean boards by construction (pcb-w016).
