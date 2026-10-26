---
name: plan-accept-tool-only-raises-version
description: Owner "accepted" a request to LOWER eval/VERSION (e099 slip -> e13) but the file did not change; tools/pcb release_in only applies a higher eN
metadata:
  type: project
---
tools/pcb release_in() takes the highest eN in a request and returns nothing when it is not above eval/VERSION's number,
so accepting a correction to a lower number (e099 -> e13, 10-25) only flips the RFC status. Check `cat eval/VERSION`
after any "request accepted" commit.

**Why:** the e13 release slipped to e099 (see [[plan-bd-defer-minutes-and-accept-tool-version-slip]]); the fix RFC was
accepted at 19:35 and the file still read e099, so the Referee's e13 release stayed blocked.

**How to apply:** for a lower number, ask the owner to write it by hand (one-line command in the [human] line), or offer
a higher release name (e100) the tool accepts. Write the RFC as a "change", not a release.
