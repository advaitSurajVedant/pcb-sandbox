---
name: review-hidden-test-not-launched-inner-uv
description: REVIEW of a hidden-test launch the Referee stopped at a guard because the candidate starts `uv run` itself inside the offline sandbox; what my launch spec lacked, the witnesses a lead can have, and the decision bead left for the PLAN
metadata:
  type: feedback
---

A hidden-test launch spec must guard what the candidate starts ITSELF, not only which commit holds its spec, and its
plumbing must have a PASSED item that only the candidate's own mechanism can produce.

**Why:** REVIEW c20261011-185357. My spec for joint-search-v2's gate 3 run (pcb-ne85) asked two commit questions and
three plumbing items. The Referee found, unasked, that the search starts each trial routing by `uv run python -m
router.fr_keepout` (place_search.py:40 at e1d8e17); the tool's sandbox has no network, UV_OFFLINE=1 and an empty
~/.cache (tools/holdout 199, 202, 222), and the runner maps `uv run python` only for the spec's command and the
scorer's pin. Every routing would fail, search() returns state 0 with exit 0 = placement-v4's placement, and the run
would have spent run 3 of 4 on a reading of the placer. The plumbing would have read PASSED.

**How to apply:**
- At the PLAN that orders a hidden-test run of a version that starts subprocesses: `git grep -n -e 'uv run' -e
  '"uv"' -e "'uv'" <spec commit> -- router/` and separate code hits from spec files and docstrings; write the guard
  ("what it starts, and can that start offline with an empty cache") and a plumbing item such as "returned setting
  other than state 0 on a board where the stored run returned another".
- A search whose fallback is state 0 with exit 0 fails silently (status ok with 4 of 4 trials exit 1): name it under
  Risks; the fix (sys.executable, a record when no trial has a value) belongs in the line's next version.
- REVIEW witnesses for such a stop, in 3 calls: `git grep -c` of the same patterns at every commit that already has a
  hidden-test answer (placement-v4 c28ee7c, the pin f5d8428: 2 spec files + 2 docstrings = answers untouched);
  `jq -c . <record> | cut -c1-1400` on the Referee's check records; `rg -n 'UV_OFFLINE|tmpfs|unshare-net'
  tools/holdout`. Say what I did not check (the runner's code path, the status count).
- The stop left a [decide] bead for the lead (ways A path release, B new version, C tool): the REVIEW records the
  options with costs and a lean in a `bd note` (through subprocess list args) and in STATUS; the PLAN decides with
  program.md at hand (Shares: the exploring line's steps come in blocks of 2 or more; a new version needs its rows).
- "Nothing routed" for a builder measure: `find runs -newermt '<cycle start>' -name '*.ses' -o -name 'router.log'`.
  `find -maxdepth 2 -newermt` also lists folders whose time moved when pcbnew loaded a board; only `-type f` counts
  as a change (0 files, 22 folders).
- Recount of a fixed-rule word from a tsv: check.py with csv.DictReader against the builder's summary.json (same=True
  per feature); empty cells shrink n; a zero on the compared side is an edge case to count.
- Cost: about $1.9 of $4, 13 calls (texts, apply.py, handoff and memory written in one message). STATUS edits by line index with startswith asserts in one apply.py (line 6 = the
  REVIEW paragraph is replaced whole; prefixes go into lines 5, 8, 40, 43; the FOR THE HUMAN line is replaced whole
  and keeps what the old one said that is still true).
- See [[plan-hidden-run-order-after-gate3]], [[review-gate3-hidden-yes-beside-data-copy]], [[hidden-test-planning]].
