---
name: review-no-step-cycle-sessions-ended-and-risks-cut
description: REVIEW of a cycle whose PLAN ordered nothing (waiting for the human's yes) - the cheap facts that show neither role did more, and how the step went to cutting STATUS.md's Risks by script
metadata:
  type: feedback
---

At the REVIEW of a no-step cycle, show "neither role did more" from a few cheap facts and spend the rest of the step on the
standing housekeeping task (the STATUS cut, pcb-n3i8); do not invent a check.

**Why:** 2026-10-13, cycle 203246: fifth cycle waiting for the yes to the track-width patch. The builder ended in 2 turns / 5 s,
the Referee in 12 turns / 47 s. STATUS.md (93 KB) is printed at every session start and is what the human decides from.

**How to apply:**
- Facts, in 3 calls: `git show --stat` of each role's commit (builder: registry/tokens.jsonl only; Referee: its 3-line handoff +
  tokens), `git status --short eval scoreboard router data tests scripts` empty, the last rows of registry/tokens.jsonl (turns,
  wall_s). Beside them: eval/VERSION, '## From the human', the waiting patch's `git apply --check`, incidents line count, newest
  comms/ops file, sha256 of tools/pcb. Assert them in the apply script so a changed fact stops the write.
- No ledger edit, no Results change, Next untouched (the PLAN's). Replace only the Now REVIEW paragraph (at most 1500
  characters; the old one verbatim to the archive).
- STATUS cut: the short lines go into a text file, one per line (no quoting trouble); the script asserts each starts like its
  old line, that every hash, number of 2+ digits, bead id, version name, 'N of M', 'N -> M' of it occurs in the old line,
  appends the old lines verbatim to comms/reviews/<date>-status-archive.md, and asserts every other line byte-equal.
  The token assert does not catch a sub-point that later Results made stale: leave those out and name them in the record.
- Command forms the sandbox refused here: `cd X; cat rel` / `ls rel` in one compound command, a redirect to `$VAR/path`,
  a heredoc after `cd` + mkdir; zsh drops the rest of a line at `echo =====` (quote it). Use absolute paths, `git -C`,
  the Write tool for files.
- 2nd use (c20261013-204742, the sixth waiting cycle; $4 REVIEW, about $1.5 spent): the Referee's 'no step' handoff carried a 'seen, not acted on (for the lead)' note (registry/pending.txt lists three superseded versions that scoreboard/evaluated.txt lacks; the waiting versions are in neither). Handling that held: cat both files, one rg for who reads them (only the Referee's fallback brief in tools/cycle.py), record it as a lettered item INSIDE an existing Risks line (STATUS stands at the 60-line cap, a new line does not fit) with a [decide] for the PLAN, name it in the Now paragraph in plain words, order nothing.
  **Why:** a note left to the lead is lost at the next 'no step' handoff unless STATUS carries it; a REVIEW orders no task.
  **How to apply:** `git status --short` WITHOUT paths lists 18 dotfiles (.bashrc, .gitconfig, .mcp.json, .vscode, .claude/loop.md ...) as untracked: character devices 1,3 owned by nobody, the command sandbox's placeholders; keep the path-limited form and do not chase them. runs/lead/review-204742/apply.py is the form for 'cut one line + new paragraph + insert an item before a line's archive pointer'.

Related: [[plan-no-answer-pin-rule-on-referee-numbers-and-scorer-crosscheck-of-builder-table]],
[[review-two-clean-prechecks-split-gain-by-raw-count-and-rulefile-check-with-control]]
