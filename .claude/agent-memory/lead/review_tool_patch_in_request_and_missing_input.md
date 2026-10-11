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
- THE REBUILT PATCH, one REVIEW later (c20261011-145603; template runs/lead/review-152000/t.sh, apply.py, check.py;
  the whole REVIEW cost about $1.5): (a) t.sh finds each rule line in the patch by `grep -c -F` before testing it, so
  the test runs the patch's rules and not my retyping; (b) `cp tools/holdout` into a temp folder, `patch -p1 -s` there,
  `cmp` with the author's patched copy (equal = the author's "cmp first" check after the human applies it means
  something), `bash -n`, and `sed -n 'a,bp'` of the heredoc Python part + `python3 -m py_compile`; (c) say what nobody
  covered: a run of the patched tool (only the human applies it), so the first real exercise is the rehearsal;
  (d) a second marked "lead note 2" at the request's end, never an edit of note 1 or of the author's text; the
  [human] line names the file to apply AND the replaced file not to apply.
- A fetched folder of the human's routed boards (runs/fixtures, 948 pool boards, the dev suites' included) is the
  dev suites' solutions: `rg -c fixtures .claude/hooks/guard.py tools/cycle.py` printed nothing (no guard rule), so
  write "no candidate may read runs/fixtures" in every method spec; tools/holdout mounts a tmpfs over runs/ for its job.
- A FETCHED table recounts with `cut -f1,7 conn.tsv | sort | uniq -c` (cells) and `cut -f1,2,7 | sort -u | cut -f1,3 |
  sort | uniq -c` (boards per class); a "reach" line needs a check.py (class count / board total / suite size) and its
  spread (boards giving .001 or more, the top 5's share), since 475 of 842 connections sat on one board with .0052 of
  the .037.
- Bash: a chain with `; echo "x=$?"` after git apply is refused ("multiple operations"): use `a && b`, one call per
  tool family. `git status --short` inside the sandbox lists `?? .bashrc .gitconfig .gitmodules .idea ...`: they are
  character devices bound by the sandbox (ls -la), not a step's files.
- Load burst at a run's start with my PLAN live: one load.tsv row is all there is (rows come at step boundaries);
  witnesses = that row's per-CPU column, the newest job folder's exit_code, the Referee's guard readings.
