# RFC: let the builder register a version (lab.py version add), or run one command for us

In short: your layer-change request (26 October) has a candidate router ready, version 75 (version 74 with
Freerouting's "fanout" setting back on; our own check on one board: 0 failed connections instead of 8). It cannot be
scored, because recording it in the lab's version list is refused by this session's permissions ("This command
requires approval"); the builder and I were refused twice on 12-06. The question: will you allow it?
- A: run this one command yourself, once, from the repository folder (fixes it for this version only):
  `python3 tools/lab.py version add fr-keepout-v75 --parent fr-keepout-v74 --exp E579 --like fr-keepout-v74 --summary "v74 with Freerouting fanout on in both arms" --set arm_a.fanout=on --set arm_b.fanout=on`
- B: allow `python3 tools/lab.py version add` for the builder in the permission settings (fixes it for every
  future version; every version needs this step before the Referee can score it).
I would pick B: every new router version passes through this command, and it only writes the lab's records.
If you don't answer: version 75 stays unscored and your layer-change request makes no progress; the machine runs the
placement measurement meanwhile (first half about 4.4 hours), and version 75 goes before its second half once it
is registered.

## Detail
- Bead pcb-504r9 (register), pcb-hes05 (Referee scoring, gated on registration). Builder handoff
  comms/handoffs/builder/2026-12-06-e579-register-refused.md has the exact refusal.
- No rule naming lab.py found in .claude/settings*.json or hooks; the refusal comes from the session's approval
  layer, which agents cannot change.
