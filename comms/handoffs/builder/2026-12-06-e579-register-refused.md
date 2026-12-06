# Builder handoff: E579 registration refused again (pcb-504r9 open)
- Ran as one plain call: `python3 tools/lab.py version add fr-keepout-v75 --parent fr-keepout-v74 --exp E579 --like fr-keepout-v74 --summary "v74 with Freerouting fanout on in both arms" --set arm_a.fanout=on --set arm_b.fanout=on`
- Refusal text, exact: "This command requires approval" (permission, not lab.py).
- Bead left open, noted. Did not claim pcb-llzwb (only after registration, per brief).
- Needs: [human] line on permission for `tools/lab.py version add`, or the human runs the command above.
