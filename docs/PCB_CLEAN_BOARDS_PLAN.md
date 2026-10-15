# The clean-boards plan (approved by the owner on 2026-10-14)

Why the plan changed, what it changes, and how the finisher should work. program.md holds the rules; this is the
background.

## What the numbers showed (the owner's review, 2026-10-14)

- Router (dev-v2, 56 real boards placed by their designers): plain Freerouting 2.4.1 made 10 boards clean, Router v21
  16 in every run (19 in some), Router v23 18. 37 boards were never clean. About 95% of connections get routed on
  average, but one missing wire or one error fails a board. The router's last new score came on Oct 12.
- Placement (place-v2, 35 boards): grid packing 2 clean, Placer v4 14, Joint search v2 15. Small boards win: of the
  12 smallest (up to 116 pads) 7 came out clean, of the 9 largest (211 to 546 pads) only 2.
- 26 of the 56 dev-v2 boards carry courtyard errors (overlapping or broken part outlines) from the designer's own
  layout. The router can't move parts, so under the old rule those boards could never be clean, and none ever was.
  Of the other 30, Router v21 made 16 to 19 clean.
- Width: plain Freerouting left 726 track_width errors on 20 of the 56 boards (wires a hair under the rule, 0.2498 mm
  for 0.254 mm, and necks between pins). Router v25 widens them: 0 width errors and no new errors on its 9 trial
  boards.
- Many failing boards are close: fully routed with 3 or 4 errors, or 97 to 99% routed with no error. Nothing re-checked
  the finished board and repaired it again; versions were judged by mean T2 (+1 point to win), not by clean boards.
- Time: 67 cycles in a row on Oct 13-14 only waited for the owner's answer about the width rule, and the next ~14 went
  into releasing it. The last days went to measuring and scoring rules, not to routing.

## What changes

1. Clean means: fully connected, no short, the board intact, and no error against the board's rule set beyond the
   designer's own board (same type on the same items). Every board can be won. The headline is clean boards per
   size band.
2. Every board gets a rule set like a designer would write for a fab (the owner's note, 2026-10-14): a common fab's
   standard limits for its layer count, the board's own stricter rules, the fab's advanced limits only where its
   parts need them, net classes from the designer's board, one width per net class (necks only between fine-pitch
   pins), minimum gaps, and teardrops. The router follows it; the scorer checks it. It replaces e8's rule (no wire
   narrower than the designer's narrowest on its net), which judged wires by one board's habits, not by what a fab
   can make.
3. The router comes back as the main line, as a finisher (below). Placement is the side line.
4. Gains are counted in clean boards; mean T2 only guards against getting worse.
5. A fast loop: try changes on the boards they target first; a full scoring only for a promising version.
6. The scorer is frozen after the clean-rule release (e9); measuring is capped at 1 step in 5.
7. No waiting cycles: "WAITING FOR OWNER:" at the top of STATUS.md's Now pauses the cycles until the owner answers.

## The finisher, in more detail

- Start from fr-keepout v25. Keep its passes; add the loop after them, inside the same 300 s. Give Freerouting the
  board's rule set (net-class widths and gaps in the DSN), so it draws each net at one width from the start.
- Check with the scorer's own DRC (eval/drc.py, the input's rules, the scorer's severities and, once e9 exists, the
  designer-error list), so the router and the score never disagree about what is wrong.
- Repairs, cheapest first: delete dangling vias and wire ends; widen thin wires to their net's width; for each
  clearance, hole-clearance, short or crossing error, delete the copper of the connections involved near it (the whole
  connection when it is short) and route those connections again with everything else fixed (Freerouting with the
  kept session, then the grid fallback); route the connections still missing; check again.
- Keep the best board seen (fewest counted errors, then most connections); never return a worse board than the one
  the loop started from. Log what each round fixed, so the Referee's report can say which repairs pay off.
- Last: teardrops on pad and via joints with KiCad's own teardrop settings (through its Python API, if this KiCad
  version can make them headless; if it can't, say so in the run card, and the lead asks the owner).
- Order of work: the dev-v2 boards that are closest to clean, then the rest by size. Every repair type that makes a
  board clean on the close boards gets tried on the large ones next.
