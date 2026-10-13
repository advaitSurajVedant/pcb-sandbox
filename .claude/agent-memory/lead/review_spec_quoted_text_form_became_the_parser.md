---
name: review-spec-quoted-text-form-became-the-parser
description: REVIEW of a stored-file class table whose word failed on a parse miss my own spec caused (one quoted item-text form became the builder's regex); how the recount found it and how the consequence was kept fixed
metadata:
  type: feedback
---

A text form I quote in a spec becomes the builder's pattern. In pcb-g8c6 (REVIEW c20261012-194433) my spec read the ends of a
DRC unconnected item "from the item text ('Pad N [net] of REF on LAYER')". The builder's regex matched exactly that, so
through-hole pads ('PTH pad N [net] of REF', lower-case, no layer) fell into OTHER-END: 84 of 764 ends, 66 of 223 OTHER-END
entries, and the word moved a band (R .00333 NO-WIDTH-REACH to .00788 WIDTH-SMALL; ESCAPE on the target board 15 to 37).

**Why:** the builder's table agreed with my recount on 35 of 35 boards under its own parse, so a recount that reuses the
parse would have accepted the word. What found it was a tally of end kinds printed first by my own parser, and the handoff's
own caveat ("223 of 382 have a track/zone end") being larger than the class the word was read from.

**How to apply:**
- PLAN: before a spec that parses item text of stored files, tally the distinct prefixes of that text over the whole input
  (one jq or Python line) and name every form in the spec, or say "any description that contains 'pad N [net] of REF'".
- REVIEW: recount with my own parse (not the builder's module, not pcbnew: a 15-line s-expression tokenizer reads
  placed.kicad_pcb in seconds), print the end-kind tally first, and class under both readings (the builder's pattern and the
  definition's sentence). Agreement under the builder's reading proves its geometry, not its parse.
- When the leftover class is the largest one, split it by end kind before reading the word (see
  [[plan-split-other-class-by-board-and-code-cause]]).
- The definition's sentence outranks the quoted example; say whose miss it was (mine) in the ruling and to the human.
- If the reading changes the size of the set a later threshold refers to ("closes at least half"), fix the set (entry list in
  a file) and the count at the REVIEW, before any screen data, taking the larger count.
- Bash here refuses `$var` and `$(...)` ("Contains simple_expansion"): use globs or a script file.
