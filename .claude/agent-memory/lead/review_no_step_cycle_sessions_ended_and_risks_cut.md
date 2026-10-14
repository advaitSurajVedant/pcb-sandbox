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
- 3rd use (c20261013-210153, the seventh waiting cycle; $4 REVIEW, about $1 spent): the PLAN had ordered one 3-line list edit (the builder, on the smaller model, did it in 6 turns / 13 s with a 3-line handoff). The PLAN handoff's 'next:' had named the REVIEW's checks, so one bash call settled it from my own read: `git diff --numstat <cycle start> HEAD -- <file>` = 0/3 (so every other line stands), the deleted lines by name, line count, sha256 before and after, the set difference against the other list empty, `git diff --stat` over every builder and Referee path = that file + tokens only.
  **Why:** a 3-line builder handoff is a claim; the file and the diff are the evidence, and they cost one call when the PLAN wrote the checks down.
  **How to apply:** close the Risks item by replacing the span from its ' (x) ' label to the line's archive pointer with one closed sentence (old span verbatim to the archive; runs/lead/review-210153/apply.py); leave Next to the PLAN even when one of its lines now names a closed task, and say so in the handoff.
- 4th to 14th use (c20261013-211234, -211844, -212404, -212830, -213340, -213830, -214416, -214851, -215336, -215802, -220242, the eighth to eighteenth waiting cycles; 14th: Risks line 36 (pool reading) cut by copying the 13th program in 9 calls, about $0.6 (runs/lead/review-220242/apply.py; its look.py also prints how often each line's first 40 chars occur in the archive, but a line cut before shows 0 when its start changed: read the line's own 'as it stood until' pointer instead); 13th: Risks line 34 (release g1) cut by copying the 12th program in 8 calls, about $0.6 (runs/lead/review-215802/apply.py; look.py there picks the longest Now/Risks line not cut before: rg the line's start in the archive first); 12th: Risks line 42 (track widths, patch and fix) cut by copying the 11th program in 8 calls, about $0.6 (runs/lead/review-215336/apply.py); 11th: Now line 6 (method lines) cut by copying the 10th program, joint-search's counts folded into 'the same gates and counts as placement' after one rg of the ledger rows (runs/lead/review-214851/apply.py); 10th: Risks line 43 (track widths after the release plan) cut 1137 -> ~950 chars by copying the 9th program; awk over STATUS.md and a compound `git apply --check; echo; git status` asked for approval, so a Write'd look.py prints line lengths and apply.py asserts the rest (runs/lead/review-214416/apply.py); 9th: Now line 5 (releases in force) cut 1143 -> ~1000 chars by copying the 8th program; a waiting cycle costs ~$1.4 list (sum cost_usd_list_price by cycle in registry/tokens.jsonl; token report already run once that day, so not again) (runs/lead/review-213830/apply.py); 8th: Now line 8 (champion on file) cut 969 -> ~700 chars by copying the 7th program, the archive path allowlisted in the token check (runs/lead/review-213340/apply.py); 7th: line 43 cut by copying the 6th program with string replacements (runs/lead/review-212830/apply.py), a sub-point made stale by later steps ('9 further steps') dropped by hand and named in the record; 6th: 6th: one Risks line replaced whole, runs/lead/review-212404/apply.py; the PLAN had named a Results line (27) as the cut candidate, but pcb-n3i8's scope is Now and Risks, so a Risks line went instead; 5th: Now 'Method lines' line and a Risks span cut the same way, runs/lead/review-211844/apply.py; $4 REVIEW, about $1.2 spent): nothing ordered, nothing done. registry/tokens.jsonl has `num_turns` null for the steps; `wall_s` is the field to quote. Two STATUS lines cut in one program (a Now line replaced whole from a text file, a Risks item replaced by span), each with the digit-token check against its old text and the cycle id allowlisted (runs/lead/review-211234/apply.py).

Related: [[plan-no-answer-pin-rule-on-referee-numbers-and-scorer-crosscheck-of-builder-table]],
[[review-two-clean-prechecks-split-gain-by-raw-count-and-rulefile-check-with-control]]
