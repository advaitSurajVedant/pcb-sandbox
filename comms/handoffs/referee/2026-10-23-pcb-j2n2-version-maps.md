task: pcb-j2n2 maps of the Freerouting line's versions          status: CLOSED
did:
- Nothing to score: every id in registry/pending.txt is in scoreboard/evaluated.txt; eval/VERSION reads e11.
- Recorded maps with `lab.py version add --backfill --replace` for fr-keepout v3, v4, v21, v34, v40, v44, v46,
  read from the code at commits b66262d2, 870f52cb, f5d84280, 3d4a87c3, da9944fc, fbb4e808, 27206b2e.
  Same stage ids in every version (read, rules, freerouting, import, legalize, reroute, stub, stitch, fallback,
  fr-ripup, dangling, pour, retry). Generator: runs/referee/pcb-j2n2/gen.py (rerunnable).
notes:
- v34's parent is recorded as v21 (v32 has no map; v34's own parent in lab is v32). Fix by mapping v32 if wanted.
- v3/v4 are partly inferred: reroute/stub/stitch/fallback left out (added v9, v15-v17).
- Stages read from code at the commit, not from run logs; params are the defaults plus the candidate's switches.
next: nothing ready for the Referee. When eval/VERSION reads e12: record e12 (see the 10-23 pcb-7hmj handoff).
