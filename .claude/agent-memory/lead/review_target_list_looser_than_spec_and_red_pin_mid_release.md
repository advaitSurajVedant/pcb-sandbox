---
name: review-target-list-looser-than-spec-and-red-pin-mid-release
description: REVIEW of a builder's target list whose "near" set is looser than the spec's close rule, beside a release build step that turned the eval/ pin test red
metadata:
  type: feedback
---
Recount a builder's target set by the spec's own rule with one python3 -c over its tsv; put the strict list on the
bead and say the submit clause reads on it. On 2026-10-14 (pcb-4mam) "near" was T2 >= .97 OR <= 5 errors: 30
boards, of which only 12 met "fully routed with 1-5 errors, or T2 >= .97 with 0 errors".

A Referee release built over several steps adds eval/ files before the pin: run
`tools/q uv run python -m pytest eval/tests/test_p1_release.py -q` yourself; red on exactly the new files is
expected, not a take-back. Write it as a Risk and put on the bead that the release step must pin them (both guards)
and that its record shows eval tests green.

**Why:** a loose target set weakens the "2 close boards clean" gate without anyone deciding to; a red pin test
nobody named turns into a surprise take-back at the release (see [[review-release-step-taken-back-suite-tests-read-live-tree]]).
**How to apply:** every REVIEW of a step that writes a target list, or adds eval/ files without a release.
