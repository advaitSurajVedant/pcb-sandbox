# Referee handoff 2026-10-23 02:38 PDT (cycle 20261023-021959-c1): pcb-olus CLOSED (v46: no gain)
task: pcb-olus Screen fr-keepout-v46 on dev-v2 against v40's 45 clean boards   status: closed

In short: version 46 of the router (the champion plus a cleanup of dangling wire ends and two extra retries) finished
its first run over the 56-board routing suite with exactly the champion's 45 clean boards: none lost, none new. The
stop rule written before launch says that if no board outside the champion's 45 is clean in the first run, nothing
can gain, so the job was stopped and the verdict is "no gain". Version 40 stays the router champion. No answer needed.

- Run 1: 56/56 rows; frozen.sha256 all OK; stop_check.py -> action stop, r1 clean 45 (26/11/8), lost [], outside [].
  Rule (b) quoted in the bead notes before `tools/gpu-run --stop e11-v46-screen-20261023-001809` (02:37).
- read_v46.py (stopped mode): scoreboard/reports/e11-screen-dev-v2-v46.{json,md}, line_gain
  {"verdict": "no", "rule": "...(b) no board outside the 45 clean in run 1: gained = 0...", "vs": "fr-keepout@v40 ..."}.
- scoreboard/evaluated.txt: `fr-keepout@v46 27206b2 no`. champions.json unchanged.
- Beside (decides nothing): Horticulture_Light_EQ r1 unclean, opens 3, T3 1; DRC still counts track_dangling 1 although
  candidate.log shows the post-retry trim found=1 trimmed=1 (retry 2 kept yes, retry 3 kept no). For the builder.
- Referee job slot is free. eval/VERSION read e11 at 02:36, so pcb-d90n step 2 (pin40 place run) still waits for the
  e12 record. Ready: pcb-yca1 (score bundle-core versions on dev-v2 like router versions).
- NEXT: claim per the lead's order (pcb-d90n if VERSION reads e12: record e12 first; else pcb-yca1).
