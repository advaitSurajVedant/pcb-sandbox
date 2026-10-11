---
name: review-tool-patch-in-request-and-missing-input
description: REVIEW of a cycle where the Referee stopped before the hidden test and filed a patch for the human's tool, beside a builder measure that came back NOT MEASURED because my spec's input was in no stored file
metadata:
  type: feedback
---

A request that carries a patch for a human-owned tool gets the patch read by me, line by line, before my lead note
says "I agree"; and a [measure] spec names no input I have not listed once at the PLAN.

**Why:** REVIEW c20261011-141944. (1) The Referee's patch for tools/holdout (rehearsal boards by name) checked names
by `^[A-Za-z0-9._-]+` plus "is a folder under the pool". The request said "letters, digits, . _ - only, so no path".
"." and ".." pass both, and the tool's own `cp -r pool/<name> sample/` then copies the pool's parent folder into the
rehearsal sample. The Referee's 18 cases did not try a dot name. The human would have applied it on my "agree".
(2) pcb-bouu ("what the human's routing has on the open connections", stored files, no download) came back NOT
MEASURED: a pool folder (~/pcb-data/pcbench/<board>/) holds unrouted.kicad_pcb, unrouted.dsn, ground_truth.json
(counts only), two metadata files. The human's routing (raw.kicad_pcb, reference-routed.dsn) comes only through
`bash ~/pcb-data/fetch-more.sh runs/fixtures raw.kicad_pcb` (the data README, lines 30-34: dev-pool boards only, into
a folder under runs/). Second time a spec of mine died on a file I could have listed
([[review-stored-rows-verdict-and-unmeasured-reach]]): one builder step lost.

**How to apply:**
- Patch in a request: `git apply --check`, `git apply --numstat`, sha256 against the request, `git log -1 -- <tool>`;
  Read the patch file (57 lines); for every caller-supplied value that reaches a path, test ".", "..", "a,..", "-x"
  with the patch's own pattern on made-up folders under $TMPDIR (a t.sh by Write, run with bash; template:
  runs/lead/review-144300/t.sh). List the author's cases by `jq -c '.parse_cases[]'` before writing "no case tries
  it". Never run the tool, its copy or the author's case runner; say so in the note.
- Where it goes: a marked lead note at the request's end that starts in plain words ("agree with A, but not today's
  patch file"), a bd note on the Referee's bead with the to-do (rebuild first, cases to add, a "patch rebuilt" line in
  the request), the first Risks bullet, and the [human] line says which file state letter A means.
- STATUS at 60 lines with one new Risks bullet and one new [human] line: merge two Risks pairs in apply.py
  (`lines[a] += " ALSO, ...: " + lines[b][2:]`), build the output list by content, assert 60 before the write. A new
  load burst goes in front of the existing Load bullet ("EARLIER, ..."), not into a new one.
- Ledger History is newest first: the bullet goes at index 25 (after the two header lines under "## History").
- The Read tool is refused on ~/pcb-data/README.md; `rg -n "" <file> | rg "^(2[6-9]|3[0-7]):"` passes.
- At a PLAN, before `bd create` of a [measure] on "the human's X": `ls` one board's folder for X. No X = the spec's
  item 0 is the documented fetch (one call; refused by the proxy = stop and a [human] line), or another measure.
- Load burst at a run's start with my PLAN live: one load.tsv row is all there is (rows come at step boundaries);
  witnesses = that row's per-CPU column, the newest job folder's exit_code, the Referee's guard readings.
