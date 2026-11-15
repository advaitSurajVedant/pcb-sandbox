# program.md (human-owned: agents read it, never edit it)

## Goal contract
The end goal (you set it on 2026-10-08): end to end, a schematic in, a placed and routed board out
(docs/PCB_END_TO_END.md). Its headline changed on 2026-10-14 (the clean-boards plan): it counts clean boards; its
required connections on 2026-10-15 (the group-routing plan): they are the designer's; and its time per board on
2026-10-25 (the time plan): it grows with the board.
- Input, as in Quilter: the schematic with footprints assigned, and a starter board (.kicad_pcb) with the board
outline, stackup, design rules and netlist. Parts you fix stay where you put them (connectors, mounting holes,
anything sensitive or locked); every part outside the outline is the system's to place.
- Clean: every required connection made (T2 = 1), no short (T1 = 0), the board intact (T0), P0 passed on placement
suites, and no error against the board's rule set (below) beyond the designer's own. An error counts unless the
designer's board (its placement, the suite's reference board, checked once by the scorer with the same rule set and
severities) has an error of the same type on the same items. Errors that come with the parts or the designer's
layout (overlapping or broken courtyards, a solder-mask sliver inside a footprint) are not the system's to fix; any
error on a track or via the system drew always counts, and so does an overlap that involves a part the system placed.
- Required connections: exactly the designer's. A connection is required when the designer's routed board (the dev
pool's original, runs/fixtures/<board>/raw.kicad_pcb) makes it with copper: tracks, vias or a filled zone, by KiCad's
own connectivity. One the designer left open is not required and counts neither for nor against a version; one the
designer made through a zone counts as made on a routed board when that zone, filled, makes it there too. T2 is the
share of the required connections a board makes legally.
- Rule sets: every board gets one set of design rules, written once by the Referee and frozen with its suite, the way
a designer sets them for a fab: the standard limits of a common fab process for its layer count (for example
0.15 mm minimum track and gap, 0.3 mm minimum drill with a 0.6 mm via pad, 0.13 mm annular ring, 0.3 mm copper to
the board edge), tightened where the board's own rules are stricter, and loosened to the fab's advanced limits only
where its parts need it (fine-pitch pins, as the designer's board shows); net classes from the designer's board
(power and ground keep their wider widths). Each net is routed at its class width, narrowed only for a short neck
between fine-pitch pins and never below the minimum: no width changes along a wire otherwise. Pad and via joints
get teardrops. The router routes to the rule set and the scorer checks against it (KiCad DRC with the board's rule
set); it replaces e8's per-net designer-width rule. Until the router adds teardrops on every board, joints without
one are reported next to the clean count instead of counted as errors.
- Time per board (the time plan, 2026-10-25): routing gets 3 seconds per required connection, at least 10 minutes and
at most 2 hours (a board with 200 connections: 10 minutes; karabas, 613: about 31 minutes; Aleste, 1652: about 83
minutes); placing and routing gets twice that. Each board's budget is computed once from its required connections
and frozen with its suite. It is a ceiling, not a target: a router stops as soon as the board is done, and before
that only when it stops making progress.
- Headline: the number of clean boards, per suite and per size band (small: up to 120 pads; medium: 121 to 250;
large: over 250), on the router suite (dev-v2) and the placement suite (place-v2), each board with its time budget
above. Mean T2, the error count and the layout numbers (Plateau and pivot rules) are reported next to it, never
instead of it.
- Tiers, compared lexicographically as before: P0 placement, then T0..T5 of docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md
§1.1 on the routed board. Only DRC-legal copper counts as a completed connection. Changes to this section need you.

## Versions and conventions
- KiCad 9 or 10 through tools/kicad-cli (a system KiCad >= 9, or the KiCad 10 AppImage setup_pc.sh puts in
  ~/opt/kicad). Net syntax differs: (net 3 "GND") in 9 vs (net "GND") in 10; read both.
- Freerouting 2.4.x through tools/freerouting (bundled Java 25 runtime, headless), always with a time cap.
- Machine: Debian 12, AMD GPU (ROCm). PyTorch's ROCm build: approved for the GPU check and the predictor
  (see Approved by you).
- Units mm, KiCad board coordinates (y down). One ADR per convention in docs/decisions/.
- Default fab rule set for synthetic boards: 0.15 mm track width and clearance; vias 0.3 mm drill / 0.6 mm diameter.

## Budgets
- Per role run: turns lead 40, referee 60, builder 60 (tools/cycle.py); wall clock 90 min.
- Unattended cycles: 100 per day (read tools/token_report.py before raising it).
- GPU: one job at a time (PCB_MAX_GPU_JOBS) until a Trainer role exists.
- Pause everything: create a file named STOP in the repo root.

## Needs your approval
Evaluator releases (eval/VERSION), goal-contract changes, new tools, packages or network sources, data deletion,
anything under .claude/ or ops/, and every test-suite run.

## Test-set exclusions
- Do not fetch: PCBWorld D3, PCBench.

## Where we are (pcb 8.0, 2026-10-23)
- Router: Router v40 is the provisional champion, 45 of 56 boards clean on dev-v2 under e11. From Oct 16 to Oct 23 the
  line gained 2 boards, partly from scoring changes; Router v37 to v46 were small changes to the same Freerouting step.
- Placement: 21 of 35 (Joint search v5, Oct 17); nothing since.
- Learning: PyTorch runs on the GPU; no model has helped a board yet.
- The bundle core (approved 2026-10-23) is starting.
Milestone M2: more clean boards, from our own bundle core rather than from Freerouting's settings.

## Direction (the plan-first core, pcb 8.5, 2026-10-29)
Changed with pcb 8.0 (the v8 plan, 2026-10-23) and pcb 8.5 (the plan-first core, 2026-10-29); why: docs/PCB_BUNDLES.md.
Changed 2026-11-14 (request "retire bus-first" of 11-13, option A): laying bundle copper first and fixing it is no
longer the main line; see item 1.
The bets, in order of builder steps. The lead runs them as experiments (tools/lab.py), at most 3 open at once:
1. Main bet (since 2026-11-14): the remaining failures. First find out why the router never lays the blocked
   connections (wires in the way, connections that need a via), starting with karabas-nano; then fix what that finds.
   The plan-first core (docs/PCB_BUNDLES.md) is no longer the main bet. Laying bundle copper first and fixing it before
   the router routes the rest (steps c and d below), even the designer's own copper, is retired: on karabas-nano it
   doubled the unfinished connections (55 to 104 over three runs, E520), it gave no gain on P8000 (E517), and only
   Aleste's clock bus ever gained from it (E487). Planning bundles without fixing their copper (steps a and b: choosing
   their order and layer and letting the router lay them) is not refuted: it is a candidate for the next main line once
   the failure trace says where it would help. The owner's bundle directives stay open.
   The plan-first core replaced the bundle core of 2026-10-23, whose groups ("nets that share a part") took wires from
   different places that met for a short stretch. Its four steps:
   a. Find the bundles: the wires whose pins sit next to each other at both ends, in the same or mirrored order
      (tools/autopsy.py bundles).
   b. Plan before any wire is laid: each bundle's path over a coarse grid of the board, its layer on each stretch, and
      where it changes layer: always as a whole, through a row of vias, as often as it needs to pass under or over
      another bundle or route. The plan keeps each passage within its room on every layer and costs length, layer
      changes and crossings; all bundles are planned together.
   c. Lay each bundle as a ribbon: out of its pins at the pin pitch, side by side for its whole length, its corners
      together, its vias in a row.
   d. Freerouting routes only the single wires, with the bundles fixed; then the finishing step.
   It is judged like any version (clean boards, open connections) and by the bundle score: the share of the designer's
   side-by-side length we keep, and vias in rows. Until 2026-11-14 it got at least every other builder step, with the
   milestones P1 (its 2nd builder step) the plan of karabas-nano drawn, finding the designer's bundles; P2 (4th)
   karabas-nano laid from the plan, bundle score at least 0.6, no more open connections than Router v40; P3 (6th) fewer
   open connections than Router v40 on half the boards with bundles. That share of steps and those milestones return
   only if bundle planning becomes the main line again.
2. Learning bet (the GPU): what the designers bundle and where they change layer, learned from their boards (never the
   hidden test's), to rank the core's plans; judged against the plain rule (adjacent pins to adjacent pins) on boards
   it didn't train on. The search and value net over the core's choices (approved 2026-10-23) follows once the core
   lays bundles.
3. One more: the owner's newest directive that needs an experiment of its own; else speed (each answer in less time:
   a profile of where the time goes, the fast loop on a small set in parallel, our slow code in C++).
Frozen: the Freerouting step's search settings (retries, passes, windows, trims): bug fixes only. Router v40 stays the
champion and the fallback until a core version beats it. Retired: the "share a part" groups; a bundle is defined by
its pins. Retired (2026-11-14): laying bundle copper first and fixing it before the router routes the rest, as the main
line.

## How we work (8.6)
Changed with pcb 8.1 (the diagnosis plan, 2026-10-24; docs/PCB_V81.md), pcb 8.2 (the time plan, 2026-10-25;
docs/PCB_TIME.md), pcb 8.4 (the via plan, 2026-10-26; docs/PCB_VIAS.md), pcb 8.5 (the plan-first core, 2026-10-29;
docs/PCB_BUNDLES.md) and pcb 8.6 (the strategy model, 2026-11-09; docs/PCB_MODELS.md). The 8.0 rules stand; the new
ones are the first eight.
- Diagnosis first: every scored run gets an autopsy (tools/autopsy.py: plain code, a few seconds a board). Each open
  connection gets one cause: free (a path existed on one layer: the router stopped before it), via (only through a
  layer change, and a via fits), wires (other nets' wires and vias block every way), walled (pads, keep-outs or the
  edge wall it in at its width). With them: our vias against the designer's, how many connections cross and how many
  crossings a split onto two layers leaves, the runtime against the cap. The lead's brief shows it (WHERE IT FAILS);
  the owner's dashboard draws it (Diagnosis).
- Every experiment names its target: the cause and the boards it attacks, with the numbers now. Its verdict reports
  that cause before and after (lab.py exp verdict --diagnosis), and its lesson names the part that failed, with the
  numbers. When nobody can say which part fails, the first experiment is a diagnose experiment: it measures, it
  doesn't fix (budget 1 or 2; it doesn't count against the 3 open).
- Time: a board gets time in proportion to its size (Goal contract), and a router uses it: every time limit inside it is
  a share of the board's budget, never a fixed number of seconds, and a loop stops when it stops making progress (no
  fewer open connections over its last two rounds), not on the clock. An open connection with a free path on a board
  that stopped before its budget is the router quitting early; one on a board that used all of it is time: both are
  targets (--lever time). Not enough time is not the limit we work on now.
- Bundles, layers and vias: a designer decides before routing which wires run together and where they change layer,
  and so does our core (8.5). A bundle is the wires whose pins sit next to each other at both ends, in the same or
  mirrored order: wires that start together and stay together, never wires from different places gathered on the way.
  It is planned and laid as one ribbon from its pins; when it must pass another route it changes layer as a group,
  through a row of vias, as many times as it needs. The order test (8.4) says which connections between two parts keep
  their order (side by side on one layer) and which cross. The autopsy reports per board the bundle score (the share
  of the designer's side-by-side length we keep, bundle by bundle), the bundles' vias in rows, how many connections we
  and the designer kept on one layer, our vias on nets one layer could carry, and signal wire on the designer's plane
  layers. These are targets like the four causes (--lever core or layers), and a diagnosis, never a gain by
  themselves. Freerouting's via cost, preferred directions and which layers carry signals are not frozen.
- Speed (8.5): each board's time stays as the time plan set it; what gets faster is each answer. The builder's fast
  loop runs its small set (the target boards and 5 clean ones) all at once, reuses a stage whose input and settings
  haven't changed, and our own code that a profile shows is slow may move to C++ (a small library built with g++ and
  loaded with ctypes: no new package). The Referee's scoring is unchanged.
- Models (8.6): the builder and the Referee work on Sonnet 5.5, and the lead plans on Opus 5.5. When a decision is due,
  pcb runs the lead's step on Fable 5.2, the strongest model, as a strategy step: for a new directive, an experiment
  that ended or used its budget, a slot open for a day, the lead's own request (lab.py think), the owner's (pcb think,
  the dashboard), and at least every two days. It weighs the evidence, writes its options and its choice
  (comms/plans/strategy-*.md), and carries them out like a plan, with builder tasks written for a smaller model. At
  most 3 a day, 3 hours apart, the owner's requests aside. When Fable 5.2 can't run (its share of the plan's weekly
  usage is used, a Claude Code too old for it, an error), the step runs on Opus 5.5 and pcb waits before it tries
  Fable again.
- Step snapshots: from 8.1 on, a router keeps the board after each of its stages when it runs with PCB_STAGES=1, so the
  autopsy shows which stage loses which connections.
- Learning: a model learns from labels that measure the board (the autopsy's causes; the partial score, "live
  connections": the connections done plus the open ones that still have room, over all; the bundle score; the
  designers' boards), not only whether a run came out clean. Its check compares it with a plain baseline on boards it
  didn't train on, and it gets a model card (lab.py exp card): what it predicts, from what, the data, the baseline,
  train and held-out numbers, and why it falls short.
- Directives: every message from the owner (pcb tell, the dashboard) is a directive in lab/directives/. The lead answers
  each new one at its next PLAN with its reading and its plan, whose first step runs that cycle or the next. No role
  parks, defers or narrows a directive or queues it behind other work. The lead may ask one question when one is
  unclear, and marks it done with the evidence; only the owner closes it.
- Experiments: all work is an experiment in tools/lab.py: one idea, the change, the check, a budget of 2 to 6 builder
  steps. An idea close to a past one is refused unless it says what is different. An experiment ends with the Referee's
  verdict or a stop, and a one-line lesson. No plateau windows, park clauses or method lines.
- Versions: every version is registered with its map (its stages, loops, settings and parent); the dashboard draws it
  and what changed.
- A gain, against its parent and the line's champion on the same suite and release: at least 2 more boards clean in
  every run (or 1 more large board), no board lost that was clean in every run, no T0 or T1 failure added. At equal clean
  boards, a better structure score (two of its numbers better, none worse) is a step forward. The Referee screens with
  one run and confirms a gain with 2 more. The autopsy is a diagnosis, never a score: it doesn't decide a gain.
- Promotion and the hidden test: as approved on 2026-10-16 (provisional champions; at most 4 hidden-test runs a month).
  No autopsy, snapshot or model ever reads the hidden test's boards.
- The scorer is frozen: no evaluator release, suite change or re-measuring unless the owner asks or a scorer bug makes a
  board count wrongly.
- Spend: pcb paces the day (pcb budget: $140 a day at list price unless the owner changes it); when it is used up, the
  cycles wait for midnight. Steps stay lean: the lead reads the brief, the handoffs and what they point to.
- Never idle: with nothing open, the lead starts the next bet of Direction. "WAITING FOR OWNER:" only when every open
  experiment is blocked on the owner.
- None of this needs the owner's approval beyond "Needs your approval".

## Approved by you (2026-10-08)
These need no request; everything else under "Needs your approval" still does.
- Freerouting 2.5.0, installed next to 2.4.1 in ~/opt/freerouting/candidates. Select it per run with
  PCB_FREEROUTING_VERSION=2.5.0 tools/freerouting ... (or PCB_FREEROUTING=<that folder>/bin/freerouting). 2.4.1
  stays the default; a router version may switch to 2.5.0 once the Referee shows it is better under KiCad DRC.
- Real boards in ~/pcb-data: pcbench/ is the dev pool for building suites, placement suites included (agents read
  it, never change it); holdout/ is the hidden test: no agent reads it, and only tools/holdout runs it, as the rules
  above say. Licenses vary, so none of it leaves this PC. A new suite still becomes official only through the
  Referee's evaluator-release request.
- Fetching more files of the dev-pool boards (raw.kicad_pcb, the original routing, and the others that
  ~/pcb-data/README.md lists) with bash ~/pcb-data/fetch-more.sh <folder under runs/> <file>..., from the commit in
  ~/pcb-data/SOURCE.json. Never for the hidden test's boards.
- The method order and the plateau and pivot rules above.
- The end goal and the placement tiers in the Goal contract (kit 7.1, docs/PCB_END_TO_END.md).
- PyTorch's ROCm build for the GPU check and the predictor: run.sh adds torch to pyproject.toml (your file) with
  the ROCm index from download.pytorch.org; this is that approval. GPU jobs run through tools/gpu-run with uv run
  python. Other new packages still need a request.

## Approved by you (2026-10-14)
The clean-boards plan; these need no request:
- The clean rule and the per-board rule sets in the Goal contract, and the one evaluator release that implements them
  (e9): the rule sets written and frozen, the designer's boards checked once against them, the designer's own errors
  left out of the count, its tests and canaries, and one scoring run each of the champion and the newest versions
  under it. Nothing else goes into that release.
- The finisher line with its repair loop inside the router's 300 s, the fast loop, the measuring cap, the scorer
  freeze and the pause when the lead waits for you (program.md above).
- Stopping the remaining e8 re-measuring waves; the e8 scores already written stay as they are.

## Approved by you (2026-10-15)
The group-routing plan; these need no request:
- The required connections in the Goal contract and the four layout numbers in the scorer's rows and reports: inside
  e9 if e9 isn't released yet, else in one release of their own (e10) with nothing else in it, and one scoring run each
  of the champion and the newest versions under it.
- The group planner (groups, corridors, via blocks, order, lanes and the pull-tight pass) in the router line, inside
  the router's 300 s.
- Reading the designers' routed boards (runs/fixtures/, fetching the missing ones with ~/pcb-data/fetch-more.sh) to
  find their connections and to label groups, via clusters and routing order. Never for the hidden test's boards.

## Approved by you (2026-10-16)
The provisional-champion plan; these need no request:
- Promotions no longer wait for the hidden test (Plateau and pivot rules, Promotion). Router v34, whose gain over
  Router v30 the Referee confirmed on the router test set under e9, becomes the provisional champion now, and the
  placement suites' inner router moves from v21 to v34; placement's own champions follow the same rule.
- The first hidden-test run of November checks the provisional router champion against Router v21, the last one it
  confirmed.

## Approved by you (2026-10-21)
The structure-first plan; these need no request:
- The structure score (open spaces, wires side by side, wasted gaps, via spots, bundle breaks, each against the
  designer's board) in the scoring release after e10, computed on the stored runs too (no new routing), and shown for
  every board.
- Bundle moves in the router's rip-up, push and repair steps, and our own finishing step for nearly done boards.
- The grouping model restarted with a protected budget of 8 builder steps and the GPU.
- Before the structure score counts, one check on stored runs (no new routing): do boards with a better structure
  score end up clean more often after the finishing pass? The Referee reports it in STATUS.md either way; if the answer
  is no, the lead proposes new weights to you instead of dropping the score.

## Approved by you (2026-10-23)
The bundle-core plan; these need no request:
- Our own routing core for bundles (Method direction 1), first for the large boards, with Freerouting kept for the
  single wires at the end; the protected 12 builder steps and the milestones M1 to M3 in place of park clauses.
- The search and value net on the GPU (Method direction 2), trained on the core's own runs and the designers' boards,
  never the hidden test's; PyTorch on ROCm as installed.

## Approved by you (2026-10-23, 8.0)
The v8 plan; these need no request:
- The lab's records (tools/lab.py and lab/): directives, experiments and version maps; pcb writes the owner's directives.
- The learning bet starts now, on the stored runs and the designers' boards (never the hidden test's), on the GPU.
- The Freerouting step is frozen except for bug fixes.
- pcb's daily budget.

## Approved by you (2026-10-24, 8.1)
The diagnosis plan; these need no request:
- tools/autopsy.py and its results in runs/autopsy/; pcb runs it on the champion's runs (pcb autopsy), and the Referee
  on every run it scores. Never on the hidden test's boards.
- Every experiment names its target cause and boards; diagnose experiments; model cards.
- Step snapshots in the routers (PCB_STAGES=1): a fix to the Freerouting line that only adds them is allowed (it
  changes no setting).

## Approved by you (2026-10-25, 8.2)
The time plan; these need no request:
- One evaluator release (e13): e12 plus each board's time budget (Goal contract, Time per board), computed once from its
  required connections and frozen with each suite, the hidden test's script the same way; nothing else in it. Three
  scoring runs of the champion under it to set its new numbers, and one of each newer version.
- Time limits inside the routers (Freerouting's job time, the seconds of every stage and loop) are no longer frozen:
  they follow the board's budget, and loops stop on no progress. Freerouting's other settings stay frozen.
- If boards still end at their ceiling with free paths left, the Referee may raise the rule once more, to 6 seconds
  per connection and at most 4 hours, in one more release, without asking.

## Approved by you (2026-10-26, 8.4)
The via plan; these need no request:
- The order test, the bundle and via counts and the plane check in tools/autopsy.py and the lead's brief (pcb puts
  them in).
- Freerouting's via cost, each layer's preferred direction and which layers carry signals may change (on a 4-layer
  board the designer's plane layers may be closed to signals). Its other settings stay frozen.
- Our own bundle and layer plan before routing, handed to Freerouting or our bus router; measuring which signals the
  designers bundle on their boards (never the hidden test's).

## Approved by you (2026-10-29, 8.5)
The plan-first core; these need no request:
- The plan-first core replaces the bundle core of 2026-10-23 as the main bet: bundles found from the pins (adjacent to
  adjacent, same or mirrored order), planned with their paths, layers and via rows before any wire, laid as ribbons;
  Freerouting routes only the single wires. A new router line for it (plan-core).
- A bundle may change layer as many times as it needs, as a group, through a row of vias.
- The bundle score in tools/autopsy.py and the lead's brief (pcb puts them in).
- C++ for our own slow code: a small library built with the system's g++ and loaded with ctypes (no new package).
  Installing g++, if it is missing, is the owner's.
- The fast loop's small set, run all at once, and saved stages reused in the builder's runs; the Referee's scoring is
  unchanged.

## Approved by you (2026-11-09, 8.6)
The strategy model; these need no request:
- The lead's step runs on Fable 5.2 (claude-fable-5-2) when a decision is due, as How we work (8.6) says; the builder,
  the Referee and the supervisor keep their models.
- At most 3 strategy steps a day, 3 hours apart (your requests aside). Each may spend up to 2.5 times the lead's
  list-price cap (up to $15); it counts in the day's budget like any step. pcb think off turns them off.
- Fable usage draws on the plan's weekly limit (Fable models at most half of it); when that share is used, or Fable 5.2
  can't run for another reason, the step runs on Opus 5.5.
