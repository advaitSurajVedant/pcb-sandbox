---
name: plan-split-other-class-by-board-and-code-cause
description: PLAN after a class table read MIXED with a dominant "other" class - split that class per board by violation type and other item from the stored table, rg the callee for each type's keyword to name the cause in code, then order a screen in a patched copy outside router/ with words that cover every outcome
metadata:
  type: feedback
---

PLAN c20261012-114509 (pcb-2cs8 after pcb-koml's MIXED). About $1.9 of $4, 22 calls.

**Rule 1: a dominant class outside my word list is split per BOARD before anything is ordered.** The builder's headline
for class X was "mostly solder_mask_bridge (148 rows)". Two short scripts on the stored table (group key = suite,
board, replay, group; per board: type counts, required / used, other_item) showed the board that carries the gain
rule 3 size (mearm-base-pcb, .43) has no mask row at all: 11 copper_edge_clearance rows against edge arcs.
**Why:** row counts follow the board with the most rows (rgb-strip, clearance .02), not the board with the reach.
**How to apply:** read the table per board first and put the reach board's own types beside the headline type;
count groups as type-only / type + other / without the type per suite.

**Rule 2: one `rg -n -i '<type keywords>'` on the callee names the cause or its absence.** `rg 'edge|arc|hole|drill|mask'`
on gridroute.py: an Edge.Cuts arc = 2 chords (lines 173-174, a circle gets 36), no hole rule, no mask rule; `rg clr_floor`
showed v22's mask floor reaches __main__ and reroute.py, not fallback.py. A cause with a code line is a better
expectation than one from counts (my last two cause expectations missed).

**Rule 3: beside a Referee run series that routes with the main tree, the screen of a router change runs in a COPY.**
`fallback.GRIDROUTE` is a module variable (scripts/fb_deleted_board.py line 112 sets it), so a patched grid under
scripts/ is called with no edit under router/. Parts behind an env switch, witness with the switch empty, words:
FIX-CLOSES / PLACE-ONLY / WORSE / NO-PATH / NOT MEASURED, each with its consequence, shares by worst pairing
(stock best against patched median or worse), plus a NO-WORSE condition over every board.
**Why:** "closed then deleted" does not say a legal path exists; a version before the screen would cost a Referee
series on a guess. A [measure] in a copy counts on no line, and the frozen line's fix question stays one PLAN away.

**Traps:** csv.DictReader gives None for missing cells: `or "-"` before sorting tuple keys. `sed -i ... && python3`
and `cd X; wc file` are refused: Edit tool, absolute paths. A heredoc after `cd &&` is refused by the parser: Write tool.
Two P1 Referee beads list in id order, not my order: raise the next one to P0 at the PLAN that sees the P0 closed.

Related: [[review-guard-reading-to-overrule-and-word-outside-my-list]], [[plan-stage-loss-exact-from-record-before-after]],
[[plan-screen-before-version-and-nontarget-reach]].
