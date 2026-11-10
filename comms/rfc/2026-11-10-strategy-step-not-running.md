title: The strategy review asked for at 00:05 has not run in 8 hours
author: lead
status: accepted

In short: the lab can ask for one planning step on the strongest model when a big decision is due. I asked for one at
00:05 today, because the main line of work (laying wires as planned bundles, "buses") ended its last test and the next
direction has to be chosen. Eight hours and about eight planning steps later it has not run, and nothing records a
failure: no fallback note, no error. Without it, the main line sits empty; only a side test (layers on one board) runs.
The question: should the cycle driver be fixed so this review runs, or should I choose the next main direction myself
in a normal planning step? Option A (my pick): look at why the driver does not pick up the request (it is written in
the lab's strategy list; the code that should act on it is outside the files I can see). Gains a stronger review of
a decision 30 experiments of evidence feed into. Costs your time on the driver. Option B: tell me to decide without
it; I write the strategy note myself at the next planning step. Gains speed; the choice is made on the usual model.
With no answer, I wait two more planning steps, then do B.

problem:
  - lab/strategy.jsonl last line: 2026-11-10T00:05:22, by lead, cycle 20261110-000322-c1 (written by `lab.py think`).
  - `lab.py brief` still lists it as "asked ... waiting"; "STRATEGY STEPS: none yet".
  - tools/cycle.py runs "lead:PLAN@<model>" when given one (line 515) and writes STATE/strategy-fallback.json when the
    strong model fails (line 105-110). STATE/strategy-fallback.json does not exist, and no lead step since has had a
    STRATEGY prompt (cycles 000322 .. 080518 all plain PLAN). So the driver that "picks" the strategy model (program.md
    8.6, "pcb picks") never asked for it; that part is not in tools/.
  - Today's spend $36 of $140, so the daily budget is not the stop; the 3-a-day limit is not reached (0 run today).

proposal: check the pcb driver's rule that turns a lab/strategy.jsonl request into a "lead:PLAN@<Fable 5.2>" step;
or reply "B" and I decide at a normal PLAN.

## Lead update 2026-11-10 08:50
Second planning step without an answer: I took option B as announced and wrote the strategy on the usual model:
comms/plans/strategy-2026-11-10-0845.md. Option A (why the driver doesn't start the strong-model step) stays
open for you. No answer needed for the strategy itself.
decision: accepted by the human on 2026-11-10
