# ADR-0008: tidiness numbers may decide a router gain (the owner's answer, 2026-10-22 06:34)
Source: comms/rfc/2026-10-21-small-board-tidiness.md, answered (A) in STATUS.md; recorded by PLAN c20261022-075719-c1.
Status: accepted by the owner; takes effect when the release that carries it (e12, Referee pcb-932l) is live after the
owner's version bump. program.md's text does not carry it yet (pcb could not apply it); this record is the reference.

- Rule: a router version that loses no board clean in every run, adds no T0 or T1 failure, keeps its mean T2 within
  .005, and is closer to the designers' boards on at least 2 of the chosen tidiness numbers and worse on none (beyond
  the run-to-run spread the Referee measures) is a gain and becomes the line's champion, as a clean-board gain does.
- Numbers: 2 to 4 of the builder's seven (vias, detour, bends, main-axis share, side by side, bundles of 3+, one-layer
  nets), each against the designer's board, picked by a rule fixed in pcb-932l before the Referee looks (the small
  boards' biggest gaps in v37's 3 stored e10 runs). The owner may veto a number.
- Unchanged: clean boards come first everywhere; the old five-number structure score stays shown and decides nothing
  (the owner's (a), 2026-10-21 20:18); screen 1 run, confirm 3 runs; the hidden test is unchanged.
