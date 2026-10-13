---
name: review-screen-pass-checks-with-control-and-half-run-witness
description: REVIEW of a routed screen's PASS whose fixed consequence is a question for the human (routing below a design's default track width), beside the first half of a scored run with no number to read; the two no-routing scorer calls with a control that must fire, the half-run witness hash, the REVIEW line split
metadata:
  type: feedback
---

REVIEW c20261012-224516 (2026-10-13): pcb-0cxr step 3 read SCREEN-PASS (37 of 37, open 49 to 7); run 2 of joint-search-v2 on place-v2 half done.
Follows [[review-one-board-gain-and-screen-null-from-class-order]].

**Rule 1: a PASS that leads to a question needs the facts that frame the question, not only the recount.** Beside the word's recount I ran two
scorer calls myself (no routing, about 10 s each through `uv run python <script>`): `eval.integrity.compare(input_pcb, routed_pcb)` (returns ok,
diffs, n_diffs, info) on the screen's own input (0 diffs) AND on the suite's unedited input (20 project-file diffs: a version cannot edit the
project file); `eval.drc.run(routed, rules_from=<unedited placed>, severity_overrides=metrics.POLICY, keep_json=<my file>)` (0 errors: the released
scorer tests a track against the board minimum, not the net class default). **Why:** the question for the human changes shape when the scorer
already calls the board legal. **How to apply:** before a [human] question that follows from a trial, ask "what would the released scorer say of a
version built this way" and run that call on the stored board.

**Rule 2: a check whose expected outcome is "nothing changes" needs a control that must fire.** The unedited-rules DRC equalled the stored one, which
is also what an ignored `rules_from` would print. Control: a copy of the unedited project with ONE change (min_track_width .2 to .3) flagged 199
track_width errors. **Why:** same family as the vacuous key-name recount. **How to apply:** write the control script beside the check at once (copy
`placed.kicad_*`, edit one JSON value, same call).

**Rule 3: half a scored run: accept on status fields and my own hash, read no row.** `<run>.half.sha.json` has keys boards, files, counted_files,
time, rows_prefix {bytes, lines, sha256}, sha256 {path: hash}; my script re-hashed the 1369 files (0 missing, 0 changed) and the rows prefix. The
record file is a dict with `checks` (13 entries: check, pre-N, post-N); print scalars and list lengths, skip `wave_rows`. Compare cmd, commit,
release, suite, scorer with run 1's record. Put "the second step may start, no further note needed" on the bead so the Referee does not wait.

**Other facts**
- Time labels in my PLAN text come from `date`, never from an estimate: "about 00:55" was 15 minutes late and the Referee had to label it.
- REVIEW line: write the plain part into STATUS and the detail straight into comms/reviews/<date>-review-<cycle>.md (pcb-n3i8; this time I wrote
  one long line and split it at " Detail: " by script, which costs the text twice).
- Before ordering the reach count the consequence names, read the closed measure that may already hold it (pcb-g8c6; my recount_g8c6.json).
- Bash: a heredoc after `&&` fails with "Parser skipped input"; awk with a pipe is refused; `bd note <id> --file f` works on closed beads.
- Cost: about $2.4, 36 calls (recount scripts 4, apply and split 2).
