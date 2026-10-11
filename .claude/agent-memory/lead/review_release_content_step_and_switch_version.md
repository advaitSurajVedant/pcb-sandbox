---
name: review-release-content-step-and-switch-version
description: REVIEW of an evaluator release's content commit (no RELEASES line yet) beside a builder version that adds a default-off switch to a registered placer; which checks cost one call each and what I got wrong at the PLAN
metadata:
  type: feedback
---

REVIEW c20261011-073602 (e7 content, pcb-xryb; placement-v5, pcb-51tf). About 22 calls, $1.6.

**Release content commit, checks that cost one call together:** `git diff --stat <before> <commit> -- eval/ scoreboard/`;
`git diff <before> <commit> -- eval/VERSION eval/RELEASES | wc -l` (0); `git apply --reverse --check <accepted patch>` on HEAD
plus `git diff --numstat` against the request's "+N -M"; `git rev-parse HEAD:<file> ...` against the blob ids a release test
pins; `rg -n "EVALUATOR\b"` outside tests to back "no score reads the name".
**Why:** the Referee's close lists files; the accepted request lists files; only a diff says whether they are the same set.
Files outside the accepted list (here the scorer's name constant and a release test I ordered) go under Risks as FOR THE HUMAN
with a default, not into an RFC (no proposal to choose from).

**A summary field named "has X" is not a witness until its script line is read:** compare.json's "main_tree_has_centre"
printed an older script's sides_ok (False everywhere by construction). The witness I took: a value that only the new model
gives (prog-cc 0 deleted) plus file times (edited module older than the output).

**Default-off switch on a registered component:** the builder's test compared 3 boards with a position tolerance. My repro on
every board by sha256 against the Referee's stored rows (runs/lead/review-080956/repro.py: also recounts the builder's table
and prints the stored T2 / T3 of every board the new version moves) took one call, about 60 s. Say which callers were not
covered: joint-search calls the same placer module with other settings.

**My PLAN's miss:** I wrote a fix version's reach for "newly clean" as the count of boards that carry the DRC type
([[plan-single-board-defect-reach]]). A board is in reach only if that type is its ONLY flag: read `flags`,
`detail.unconnected_legal` and `detail.error_types` in the same stored row (a123: flags T2 and T3, 1 of 162 open; the ledger
note already said so).
**How to apply:** at the PLAN, one jq over the best version's rows for the target boards before writing "reach N"; at the
REVIEW, print the moved boards' stored tiers: boards that are clean under the old version and moved by the new one go under
Risks beside the reach.

Bash forms: `rg -h` prints help (use --no-filename); `sed -n Np file | cut -d'|' -f5` reads one ledger cell; apply.py with
startswith anchors and a count check before any write did STATUS and the ledger in one call.
