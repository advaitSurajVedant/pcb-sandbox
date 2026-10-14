---
name: review-two-clean-prechecks-split-gain-by-raw-count-and-rulefile-check-with-control
description: REVIEW where both pre-checks of a fix version come back clean (Referee stored-board words AGREE / NO-COST, builder measure HOLDS on boards outside the trial set); what to recount, what to check myself, and the command forms the sandbox parser refuses; 2nd use: a NO-COST word on stored routes where my own order double-counted a log counter pair and named a control board as treated
metadata:
  type: feedback
---

REVIEW c20261013-185907: fr-keepout-v25's two pre-checks, nothing scored, no answer of the human. Whole REVIEW
cost about $2 of $4 with the points below; the three refused commands at the start cost about $0.15.

1. A clean word still gets split. The builder's dC +15 under the new rule was +14 of the OLD side's own loss (its
   thin pieces get deleted) and +1 spread; as routed (C_raw) the sides were equal. **Why:** told as "+15" the human
   reads a gain the fix does not make. **How to apply:** for a fix measured under a rule that deletes pieces, report
   both counts (as routed, after deletion) per group "switch acted / did nothing", and write "loses no connection",
   not "gains N". Related: [[review-fix-trial-handoff-numbers-from-first-attempt-and-fallback-rule-two-sided]].
2. When a handoff says "I did not compare my preparation with the Referee's", do the comparison myself if the
   inputs are tables: here placed.kicad_pro (JSON: net_settings.classes, netclass_patterns, design_settings.rules.
   min_track_width) against the Referee's limits.tsv, net by net, plus a CONTROL count showing the check can fail
   (nets whose limit lies above the board minimum). 3 small scripts, no routing.
3. Equal route seconds on both sides to 0.1 s on several boards: check that both sides were routed (file times of
   routed board and router.log per side, byte equality across sides) before calling the off side a control.
4. A word clause "no T0 or T1 failure" must name the scorer FORM when one form reads T0 false on every row (the
   rule file's form). Mine did not; the Referee spent 27 extra calls on two more forms and said so. Not struck.
   Calls added AFTER a table was read: accept only with checksums written before and file times that show the order;
   label what rests on them "a description, no part of the word".
5. Read the time column of a pre-check too: new rule files cost 9 to 17 percent route time on 14 boards (one board
   3.6 times on both sides, so the rule file and not the switch). Carry it into the wave estimate.
7. 2nd use, REVIEW c20261013-200045 (a NO-COST word on the same stored routes, about $2.1 of $4):
   - A count I took from a log pair "A+B" was a double count: the code adds B into A
     (`info["ses_widened"] += info["ses_class_widened"]`), and A's remainder was the pin's own clamp, logged on the
     OTHER side too. I had ordered "67 widenings on 4 boards"; right was 32 on 3, and the builder copied my list of
     4 into its script unchecked. **Why:** a wrong treated/control split in my order becomes the measure's design.
     **How to apply:** before a log counter goes into an order, rg the key in router/ (two lines) and read the same
     key on the control side; in REVIEW redo the split from the logs, not from my PLAN.
   - Byte-equal score files on both sides of 13 of 14 boards looked like one board scored twice. Check in this
     order: read the scoring call (which folder per side), sha256 of the routed boards per side, then an independent
     list of what the switch changed: pieces with the same ends, layer and net in both routes whose width is larger
     (regex over the board text, no pcbnew). That list beat the builder's proxy (it missed a net).
   - When every count is 0, say what the word rests on (the zeros + the method control), not on the net list; and
     diff EVERY error type per board, since the builder's table lumped the non-copper types into "other".
   - A Referee rule paragraph for a future release: read each stop condition against the stored record shape of a
     MIDDLE wave (one rows file per run made "post stamped before the rows file's last write" true for every wave
     but the last). Not struck, sent back as "make exact before any row".
   - A cut task whose spec names text markers: count the markers first (0 hits here), before promising it "at REVIEW".
6. Mechanics that were refused here: a heredoc (cat > f <<'EOF') whose body has braces and quotes; `python3 -c`
   with a multi-line program; `cd X; rg ... relative/path`. What works: Write the script file, then `python3
   file.py`; rg with an absolute path and no cd. STATUS and ledger edits: one apply.py with idx(prefix) asserts
   (exactly one line starts so), sub(old, new) asserts (occurs once), a 60-line assert, and the replaced lines
   appended verbatim to the review file by the same script.

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of two clean pre-checks of a fix version (Referee words + builder measure on other boards)](review_two_clean_prechecks_split_gain_by_raw_count_and_rulefile_check_with_control.md) — split a gain by as-routed count; rule-file check with a control; refused command forms; 2nd use: a log counter pair I double-counted in an order, widened pieces by geometry, every error type diffed
