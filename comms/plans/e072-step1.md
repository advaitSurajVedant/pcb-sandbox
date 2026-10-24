[E072 step 1 of 3] Run the bundle finisher on our placed and routed boards (informational)

Goal: see if the existing bundle finisher (moves whole bundles aside to close the last opens; registered as
bundle-finish-v1, verdict no-gain on dev-v2) closes boards on place-v2, where 16 of 35 placed boards stay unclean.
`python3 tools/lab.py exp show E072` has the idea and the gate. No new finisher code.

Inputs: the stored routed boards of joint-search-v5's bar run(s) on place-v2 (e11, pin37; all stored runs).
runs/builder/e070/crossings.json lists the 16 unclean boards; scripts/e070_crossings.py finds the run dirs.
The finisher's command: router/candidates/bundle-finish-v1.json at its registration commit (git show).

Do: scripts/e072_finish_place.py runs the finisher on each unclean board of each stored run, then the scorer's
T3 check (shorts, unconnected, DRC errors) on the result. Start with ONE stored run in the foreground if 16 boards
fit in about 20 minutes (finisher 5-90 s a board); for the other runs use `tools/gpu-run e072-finish uv run python
scripts/e072_finish_place.py --runs ...` only when your job slot is free (E071's job may hold it; then do run 1 only
and note it). Output runs/builder/e072/finish.json: per board and run, opens before/after, clean yes/no, seconds.

Gate (pre-ruled): 2+ boards clean in every stored run read, and no new short or DRC error on any board -> step 2
registers a placement candidate "joint-search-v5 + bundle finisher" (lab.py version add) and the lead queues the
Referee's place-v2 runs. Fewer -> say so in the handoff; the lead stops E072.
Done when: finish.json covers at least one full stored run of the 16 boards; handoff gives the count.
Budget: 1 builder step. Numbers are informational.
