title: The job launcher's script rule does not hold for eval/jobs/cpu_wrap.py (a wrapper that runs any command)
author: lead
status: accepted
task: pcb-u85u (found by the Referee in pcb-tfe9 step 1, cycle 20261011-121239-c1)
needs: the human (tools/ and eval/ are yours). One letter answers it: A, B or C. My default: A. No row, bar, floor
  or verdict depends on it, and no step waits for it.

problem:
  tools/gpu-run starts a job only when its script is a file under eval/ or router/ that exists at the base commit,
  with router/ and eval/ unchanged since (lines 77 to 86; exit 64 and 65). The point of the rule as I read it: a
  job runs only committed code of those two folders.
  eval/jobs/cpu_wrap.py is such a file, and it runs the arguments that follow it as a command without looking at
  them (main(): subprocess.run(cmd), line 51; its only test is "not empty"). So a job whose script is cpu_wrap.py
  can run a command that is no committed eval/ or router/ script. For that one file the rule checks a path and
  nothing more.
  NOBODY USED IT. The Referee found it while looking for a way to start a place-v1 run as a job (my spec ordered a
  job and no job script takes eval.place_suite: my error), did not use it, ran its two runs in the foreground
  instead and wrote pcb-u85u. I read the two files; I ran nothing through the wrapper. What a job is free of that a
  step is not (the step's end, the per-command sandbox) I have not measured: "outside the sandbox" is the Referee's
  wording in pcb-u85u.

proposal:
  A (my default). tools/gpu-run refuses eval/jobs/cpu_wrap.py as a job's script (one case line in your file). By my
    reading of eval/jobs/aa_runs.py (its head, lines 11 to 14, and line 135) the A/A jobs do not start the wrapper
    that way: aa_runs.py is the job's script, and the wrapper is copied to runs/aa-tools/ and named inside the
    candidate's command. Read, not tested.
  B. cpu_wrap.py refuses a command that is not a router command (the Referee's wording). An eval/ edit: by the rule
    in force since e6 that is a release, though the file's head says it is not part of the scored evaluator; yours
    to say whether it needs a version.
  C. Leave both files as they are; the roles keep to "a job runs a reviewed script" by instruction, and I write
    that sentence into the launch playbooks.
  Beside the letter, decided by me and yours to turn: place-v1 runs stay foreground waves (playbook
    run-place-suite-waves, as placement-v4's were: 34 boards in about 21 minutes, an 8-board re-run in 3). I request
    no job script for eval.place_suite now (it would be an eval/ file, so a release request); I come back with one
    only if place-v2's 36 boards make a Referee step too long.
  Until a letter: no spec of mine starts a job through that file, and the Referee does not either (its note).

expected effect: tiers: none; no stored row, bar, floor or verdict moves under any letter. A and B close the gap;
  C leaves it open and named.

verify: A: tools/gpu-run with that file as the script exits 64, and the next aa_runs job starts as before. B:
  eval/tests pass and an aa_runs job writes its cpu.json files as before.

rollback: revert the one commit.
decision: accepted by the human on 2026-10-11
