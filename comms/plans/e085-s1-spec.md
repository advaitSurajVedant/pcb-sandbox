Goal (E085 step 1 of 3; `python3 tools/lab.py exp show E085`): after the router is done, route every open
connection of class free or via: first a one-layer path, then (only if none fits) one via with two one-layer halves.
Owner's message D008: no vias first, layer change last.

Inputs:
- E083's finisher router/finish/grouped_vias.py (arm alone works: 0 shorts, 0 new DRC errors) and scripts/e083_run.py
  <board> <arm> [run] [budget] (writes a scorer-shaped dir + rows.jsonl). Results of E083: runs/builder/e083/s1.json.
- The champion's stored run r3 (the one E083 used) of the 13 unclean dev-v2 boards; autopsy classes per open in
  runs/autopsy/fr-keepout@v34-e9-r3*/*/<board>.json (key "classes", "connections").
- Clearance = max(autopsy, netclass, pad_to_mask) as in E083 (the autopsy's 0.15 mm is too low on 120-channel).
  Track width = the net's netclass width (power nets: mppt 2, hm-mod-rpi-rtc 1, dropbot 16 power opens).

Do:
1. Add arm "path" (opt-in, nothing else changes): for each open of class free or via, try a one-layer path on each
   layer at that clearance and width; if none fits, E083's via halves (spots chosen alone). Keep a connection only if it
   fits. Record per open: closed one-layer / closed via / failed (no path at real clearance / no via spot / half blocked).
2. Run arm path on r3 of all 13 unclean boards, foreground, 4 at a time, per-board cap 120 s (Aleste may hit the cap;
   that's fine, record it). Score with the scorer as e083_run.py does.
3. Write runs/builder/e085/s1.json: per board opens before/after per cause, clean yes/no, shorts, DRC errors and types
   against the stored run, seconds, and the per-open failure counts.
4. `python3 tools/lab.py exp step E085 --note "<boards clean on r3; free and via opens closed; failures by reason>"`.

Done when: s1.json exists for 13 boards and the step is noted. Stop rule (pre-ruled, in the experiment): r3 makes 0
boards clean AND closes under a third of the free opens on the 5 small boards (hm-mod-rpi-rtc 1, mppt 3,
Horticulture 6, Balthazar 9, P8000 24) -> say so in the handoff; the lead stops it. Otherwise step 2 = r1-r2 and
register a version.
Budget: this one builder step. Numbers are informational (only the Referee's count).
