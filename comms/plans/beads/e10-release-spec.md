Goal: the owner's two answers of 2026-10-20 15:02 (STATUS.md, Now) as ONE evaluator release, e10, nothing else in it
(the scorer stays frozen otherwise; program.md, Plateau and pivot rules, "unless you ask for one"):
 (a) the routing suite dev-v2 at 600 s a board instead of 300 s (place-v2 keeps its 600 s);
 (c) the designers' wide widths written into each board's frozen rule set, on dev-v2 AND place-v2, so a router must
     route those nets at that width like today's class widths, and the scorer checks it the same way.
This is measuring work the owner asked for (counts toward the measuring share; allowed).

Inputs
- eval/suites/dev-v2.json: budget.wall_s_per_board = 300; run_suite.py line ~143 reads the budget from the old
  manifest whose sha256 load() checks, so the new budget needs its hash recorded the way e9 recorded its files.
- eval/rulesets.py (make, board_rules, class_values, _class_param): how per-board rule sets and class widths are written.
- data/features/net_widths/{dev-v2,place-v2}/<board>.json and summary.json (builder data check pcb-5hdy, informational):
  per board, the nets the designer drew at >= 1.5x the rule width and >= 0.3 mm (357 connections: 216 on 25 of 56
  dev-v2 boards, 141 on 16 of 35 place-v2 boards). Recompute what you use from the designers' boards yourself.
- Model release: comms/rfc/2026-10-15-e9-release.md and eval/RELEASES (lines: name, commits, note).
- Your playbooks for releases and the canary (tools/pb.py list --all; rg "canary|release").

Width rule (propose it in the request; change it if the data says otherwise, and say why):
- for each such net: rule width = the narrowest width the designer drew on that net outside the necks the rule set
  already allows (fine-pitch pins), rounded down to 0.01 mm; only when that is >= 1.5x its class width and >= 0.3 mm.
  Clearance stays the class's. So the designer's own copper meets the new width by construction.

Checks before the request (all must pass):
1. Canary: the designers' own copper through the FULL scorer on every board whose rule set changed: no new error from
   the widths (per-board error counts before vs after, in a table).
2. The rule bites: on 2 boards, a routed output narrower than the new width (v34's stored output, runs/eval/
   fr-keepout@v34-e9-r1/<board>) now reads a width error on those nets, and boards without wide nets score exactly
   as under e9 (same rows on 3 such boards).
3. eval and scoreboard tests green (tools/q uv run pytest eval/tests scoreboard/tests).

Done when: the release is staged (draft RELEASES line, not active; eval/VERSION is the owner's), checks 1-3 green,
and a request in comms/rfc/ (skill: write-rfc) asks the owner to set eval/VERSION to e10. It starts "In short: ...":
both changes were approved 2026-10-20; how many nets and boards per suite get a width; that the hidden test stays as
it is (300 s, rule h3; tools/holdout is the owner's); that program.md's Goal contract (Headline: 300 s; Rule sets:
class widths) needs the owner's edit for both; and the re-score plan: one dev-v2 run of Router v34 under e10 first
(it sets the bar for the fr-time600 line), then one place-v2 run of joint-search-v5; v34's 2 more dev-v2 runs only
when a fr-time600 version screens. Then leave this task in_progress with the note "waits for eval/VERSION = e10";
the step after the owner's bump records the release and launches v34's dev-v2 run (tools/gpu-run, bare command).

Budget: 2 Referee steps. If check 1 or 2 is not green by the end of step 2, split: request e10 with the 600 s budget
alone, and write the widths up as a follow-up task (bd create ... --deps discovered-from:<this id>) with what failed.
