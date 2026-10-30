from pathlib import Path
R = Path("runs/builder/e223")
t = (R / "step3_table.md").read_text()
tail = """
## Result (informational): NO-GO, same as step 2
- karabas-nano: 2 of 21 accepted (11, 12: same two as step 2), opens 10 -> 10, DRC unchanged, bundle mm 1008.1 -> 997.5, vias in rows 88 -> 88.
  P8000: 1 of 13 "accepted" (bundle 8, nothing laid, board unchanged), opens 18 -> 18 (step 2 got 17 by luck of Freerouting), mm 1861.0, rows 8 -> 8.
  (Bar: 5 of 21, or +0.10 bundle score: not met. tools/autopsy.py bundles needs the designer's raw board for the score; only mm and rows are shown.)
- The crossing cost works where the ribbon path search runs: bundle 8 on karabas would have cut 23 nets on the empty-board path, 16 with the cost; bundle 6 no path left
  at cost 8 or 100. But cost 100 gives the same count as cost 8 (bundle 7: 18 / 18 / 18): the fewest nets any ribbon path crosses is 11-18 for most bundles,
  far over the cap of 8 (over cap: karabas 13 of 21, P8000 7 of 13). A ribbon between two dense chips crosses the escape wires of every pin on the way.
- Second finding: on 9 of karabas's and 8 of P8000's bundles the core finds NO ribbon path even on the board with all other copper removed (pin row of a two-row
  connector hemmed in by its own pads: 0 start cells, J6 etc.), then lays single wires; the cost cannot act there.
- Where the cap held (karabas 3, 15, 18: 5 nets; P8000 5, 10, 11: 3-8 nets) the ribbon was laid (3 of 5 wires at best) and Freerouting with 120 s+ still left 5-6
  more opens than before (karabas 3: 10 -> 16). The displaced nets do not fit back beside a ribbon, whatever the budget.
- Lesson: the part that fails is not path choice; the ribbon needs ~15 nets' copper out of the way, and the routed copper has no room for it after the fact.
"""
(R / "step3.md").write_text(t + tail)
