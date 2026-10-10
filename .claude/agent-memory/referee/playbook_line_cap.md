---
name: playbook-line-cap
description: tools/pb.py lint fails an active playbook over 80 lines; score-candidate-release is at the cap; how to add a bullet anyway and where the champion-update command lives
metadata:
  type: project
---
`python3 tools/pb.py lint <name>` fails a playbook longer than 80 lines ("split it or move steps into a script").
playbooks/active/score-candidate-release.md is at exactly 80 lines since bullet 25 (2026-10-10, pcb-j7g): a 9-line
bullet failed the lint, a 2-line one passed.

**Why:** the lead edits and splits playbooks; a referee may add a bullet but should not trim other bullets to make room.
**How to apply:** get the id with `python3 tools/pb.py next-id <name>`, keep a new bullet to the free lines, put the
details in the script's docstring and point at it, lint after the edit. If there is no room, say so in the handoff so
the lead splits the playbook.

The champion update itself is scoreboard/tools/set_champion.py (single-run entries with champion_run only; --dry-run
first; it does not write a 3-run bar, see [[noise-floor-files]] and [[champion-run-lookup]]).
