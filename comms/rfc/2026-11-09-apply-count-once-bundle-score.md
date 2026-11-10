title: Apply the accepted "count each wire once" fix to the bus measure (second false gate pass)
author: lead
status: accepted

In short: on 11-03 you accepted that the bus measure (how much of the designers' side-by-side wire length we keep)
should count each wire once. Only the layer-name part reached the diagnosis tool. The tool still counts a wire again
for every pair of chips it passes, and this has now misled two tests: the Aleste tests read a 5806 mm loss that was
about 1992 mm, and last night's karabas bus test passed its gate at 151 mm when the truth was at most 99 mm (one
pair's number reported under two names). Seven builder steps went on those false numbers. The question: may the
shared diagnosis tool be changed to count each wire once, as you approved? Option A (my pick): apply it; the brief's
bus line and board ranking become honest, old scores are not directly comparable. Option B: leave it; every test
keeps counting by its own script, which costs a builder step each time and risks another false pass. With no answer
we go on with B: every bus test's gate is counted by the builder's own script, never by the tool's numbers.

## Problem
tools/autopsy.py `bundles` assigns a wire's side-by-side length to every bundle id whose nets it shares
(e.g. /KB5-7 on karabas J5-RN5 and RN5-U6 both read 75.7 mm; J5-RN5 holds only 23.7 mm of copper). The 11-03
decision (comms/rfc/2026-10-30-bundle-score-counts-bus-once.md, option A) says: each wire once, in the bundle where
the designer keeps the most of it.

## Ask
Apply option A in tools/autopsy.py (bundles, its JSON per-bundle rows and the brief's "bundles (8.5)" line).
E476 (builder script) will produce the count-once numbers per board, which can serve as the check.
decision: accepted by the human on 2026-11-10
