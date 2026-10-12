---
name: review-run3-ruling-and-missed-cause-expectation
description: REVIEW of run 3 of 3 of a version on place-v2 with two Referee decisions left for me to overrule, beside a builder class table whose word (OTHER-ERROR) missed my PLAN expectation; the stored-record count that sizes the builder's new cause
metadata:
  type: feedback
---

REVIEW c20261012-095417 (pcb-jy5i step 3; pcb-w2nj word OTHER-ERROR). Cost about $2.0 of $4, 17 calls.

**Rule 1: equal counts are not a join.** At the PLAN I saw 16 solder_mask_bridge errors on the placed board and 16
open connections on the same board and fixed my expectation (and a sketched version, v23) on the mask text. The
table read A 1 of 16. An error type that is already in p0_drc.json (before routing) and still in routed_drc.json
with the same count is NOT deleted copper: it costs errors, not connections.
**Why:** the count coincidence cost a builder step whose most likely word I had named wrongly; the consequence
rule (fixed words) still held, so nothing was built on it. Say the miss in STATUS in one sentence.
**How to apply:** before fixing words around a suspected cause, read the router's one-line record in router.log:
`fallback.batches[-1].score` = [shorts, open, errors] after the fallback's last batch (confirmed on one board only:
LED_port-status 6 = the builder's open-before-cleanup). `row.tiers.detail.unconnected_legal - that open` > 0 =
connections lost after the fallback (cleanup deletions of any type plus scorer pruning). Summed over req per board
/ n = an UPPER BOUND of "fallback copper deleted" from stored files, no routing: place-v2 under placement-v4,
.0245 / .0253 / .0236 of mean T2 in runs 1 to 3 (of .082 open), 12 to 14 of 35 boards. `minima.min_clearance`
read 0.0 on all 35 boards (not followed up). Count the same on dev-v2 before a PLAN treats it as a router target
(parked line = reopen question).

**Rule 2: a Referee decision "for the lead to overrule" gets a ruling on the bead in the same REVIEW**
(`bd update <id> --append-notes`), with my own witness, so step 4 does not wait. Witness for "run from the main tree
counts": own sha256 of <run>/place-v2/<board>/place/placed.kicad_pcb, run 1 against each later run (35 of 35), and
`router.tree` of the rows (one archive tree for the pin in all runs). The path has `place/` in it on place-v2.
**Why:** router/ had left run 1's tree (a pending version's default-off switch), which my PLAN had foreseen as
"worktree or its own ruling"; the Referee chose the ruling and built a 17th closing check for it.

**Sizes (place-v2 scoring run):** 12 foreground waves of 3, 42 min, about 60 tool calls, about $2.4. Write "run",
never "launch" or "job" ([[review-foreground-runs-in-place-of-job]]: I repeated that wording error here), and name
60 calls for a run step, 45 for the verdict step.

**Counts:** run of the line's best + a [measure] with no line = no count; one History line "no change", next cells
of the two rows touched, one note under each line.

**What paid:** look.py (3 runs' rows: n, P0, mean T2, clean, clean flips, T2 spread per board) + look2.py (table.tsv
classes and nets against routed_drc.json of all 3 Referee runs) + apply.py with `--dry` (passed first time: asserts
on heading indices, the [human] line's sha, `rep()` with count == 1, ledger inserts in descending index order).
Room for a new Risks reading at 60 lines: prefix it to the bullet on the same topic with "NEWEST ... OLDER:".
Results at 60 lines: merge run 1's and run 2's lines, add run 3's.

**Traps (Bash guard):** a heredoc that holds braces next to quotes is refused ("brace with quote character"), and
so is `cmd | cut ...; echo; cmd2 | cut ...` ("multiple operations") and `sed -i ...; uv run ...`. Write scripts with
the Write tool, fix them with Edit, and send one `cd ... && uv run python x.py | cut -c1-N` per call (several calls
in one message). Board ids on place-v2 are doubled (LED_port-status_LED_port-status).
