---
name: plan-most-spots-clean-placer-lands-bad
description: When most generated big-part spots route clean and our placer's spot does not (E594 avr_frs 7/10), the next step is a pose read plus a re-place-on-failure loop, not a search for the designer's spot
metadata:
  type: project
---

E594's e596 job (12-07): avr_frs IC1 at 10 generated spots x3 fills; 7 spots clean 3/3, FREE 6/5/5 (record 5/5/4). The 3 failing spots share one grid cell.

**Why:** the placer is not missing a rare good spot, it lands on a bad one; pick bias is not the story (21/21 v 0/6). A budget-exhausted bet with such a result ends on the Referee's read, not `exp stop` (a "stopped" label on a met GAIN rule misleads the dashboard).

**How to apply:** first an offline diagnose (no slot): our part's cell/turn v the failing spots (POSE RULE v LOOP), and count candidates on the unclean record boards never given the generator (runs/lead/e14_unclean.md lists the 14). Then a loop that only re-places when the route is unclean (cannot lose a clean board). Also: `lab.py exp new` numbers experiments itself; a job named e596 is not experiment E596, so read the id back before writing it into beads. Related: [[plan_gain_in_opens_not_clean_count]], [[plan_search_winner_is_designer_shape]].
