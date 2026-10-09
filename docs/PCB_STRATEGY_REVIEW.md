# Strategy review, October 2026: fix the scoreboard before scaling the search

How to use this note (lead and Referee): program.md turns it into rules ("Method direction", "Plateau and pivot
rules", "Approved by you"); this is the evidence behind them, and where the two differ, program.md wins. The table
"Thirteen moves ranked by expected value" is the work list in order; when kit 7 came to a running sandbox, its first
tasks were created (titles start with [measure] or [fr-keepout]). Numbers are as of the review (v13, dev-v1,
2026-10-08); current ones are in scoreboard/. The human approved: Freerouting 2.5.0 next to 2.4.1, the real boards
in ~/pcb-data, the noise-aware rules, and the new method order. Everything else marked "needs your approval" below
still needs a request. Names in the sandbox: the "canary suite" below is the quick suite (eval/canaries are the
deliberately broken boards); the hidden test runs only through tools/holdout, and its split is by board author, not
by source repository. Since kit 7.1 the end goal is end to end (docs/PCB_END_TO_END.md): fr-keepout becomes the
inner router, and rip-up search, AlphaZero-style search and learned controllers fold into the joint search there.

Your sandbox's basic design is sound, but as configured it is more likely to fail on measurement than on method. Three things work in its favor. The referee is exact (KiCad DRC, so there is no proxy objective). The builder loop uses the same fresh-session, commit-per-change design as GR-Evolve, the closest published analog. And the main-line-plus-exploration policy is one that bandit theory and R&D practice both support. What is broken is the signal the loop steers by. Champion v13 beats plain Freerouting on the dev mean only because 90 near-ceiling synthetic boards outvote the 7 real boards, and on those real boards it is worse (T2 .8235 vs .8995; 3 vs 4 clean). Those 7 boards hold 94% of the remaining gap, yet they can confirm a change only when all seven agree, and at your noise estimate the gain and plateau rules misfire. The highest-value moves are cheap:

- Measure the noise and attribute every real-board loss.
- Run the two routers you already have as a per-board portfolio (dev T2 ≥ ≈.992 if per-board results hold).
- Re-baseline on Freerouting 2.5.0, released 5 October 2026 (the maintainers report a clean rate of 30.9% → 74.8% over 2.4.1, though their own per-board rows support about 69%; needs your approval).
- Grow the real-board set from PCBench (needs approval).

Next, fix the handoff from KiCad to Freerouting. KiCad exports zones as planes that Freerouting crosses by default, Freerouting has no thermal-spoke model, and only part of the rule set transfers. Then replace delete-on-violation with a reroute loop. Build the own router first as a residual router that is legal by construction. Put targeted rip-up search ahead of AlphaZero-style search, and start that search only if a measured test of net-order sensitivity says order matters. Published evidence for search and learning at real-board scale is thin, and no vendor's near-100% claim has been independently verified.

## A sound loop is steering by the wrong boards

Start with what the plan gets right, because the fixes below keep it. The referee scores real KiCad DRC on the routed board. That avoids the trap that sank RL macro placement, where the training proxy correlated with routed wirelength at only Kendall τ = 0.402 and the critics concluded that optimizing it "is not a sound physical design strategy" ([Cheng et al.](https://arxiv.org/abs/2302.11014v3)). The builder loop (fresh agent session, one change, a git commit, history as memory) has the same structure as GR-Evolve. GR-Evolve evolved open-source VLSI routers this way and cut detailed-routing wirelength by up to **8.72%**, though many design–router pairs gained almost nothing ([GR-Evolve](https://arxiv.org/pdf/2604.22234)). A greedy one-change loop is not the weak point: an independent benchmark found a simple (1+1) loop competitive with FunSearch, EoH and ReEvo in most settings ([Zhang et al.](https://arxiv.org/html/2407.10873v1)). Committing most of the budget to one line, with a protected share for exploration, is what theory prescribes when each line improves with investment: the best offline policy then commits to a single arm ([Heidari, Kearns & Roth](https://cis.upenn.edu/~aaroth/Papers/decayingbandits.pdf)). That split also fits the 70/20/10 innovation-portfolio benchmark ([Nagji & Tuff](https://hbr.org/2012/05/managing-your-innovation-portfolio)).

The weakness is the signal the loop steers by. Back-solving plain Freerouting's synthetic mean from your figures shows where v13's lead comes from:

```
v13 − plain Freerouting, dev mean                          +0.0032
  90 synthetic boards   (0.9992 − 0.9898) × 90/97    =     +0.0087
  7 real boards         (0.8235 − 0.8995) ×  7/97    =     −0.0055
gap to 1.0, in board-units:  synthetic 0.07 · real 1.24  →  94% of it sits on 7 boards
```

**The champion is a synthetic-board specialist that loses to its own baseline where the gap lives.** The mean rule cannot see this because each real board carries 1/97 of the vote. Other agent loops show the same pattern. On MLE-bench, validation scores kept rising while test performance plateaued, and choosing by test score would have added 9–13 points of medal rate ([AIRA-dojo](https://arxiv.org/html/2507.02554)). Most LLM-evolved bin-packing heuristics did not generalize beyond the benchmarks they were tuned on ([Sim et al.](https://arxiv.org/abs/2501.11411)). Synthetic boards also cannot rank strong routers. On PCBWorld's synthetic test split, Freerouting, KiCadRoutingTools and a PPO policy all reach a **clean pass of 1.00**, and only the real boards separate them ([PCBWorld](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/PCBWorld.pdf)). PCBWorld also measured why. Its synthetic boards had **2.96 pads per 100 mm² versus 7.04** on real boards. Their 2-pin nets spanned 0.386 of the board diagonal versus 0.203. Their pads-per-net count peaked at 3, where real boards follow a Zipf law with 64% 2-pin nets ([PCBWorld generator](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/tools/datagen/synthetic_generator/README.md)).

Seven real boards also cannot carry the decisions placed on them. Computed for this report:

```
paired sign / Wilcoxon test, 7 boards:            7 of 7 agree → p = 0.016  ·  6 of 7 → p = 0.125
smallest ΔT2 detectable (80% power, paired sd 0.05):    7 boards 0.064 · 30 boards 0.027 · 100 boards 0.015
best of 20 useless variants looks better by:            7 boards +0.035 · 50 boards +0.013
```

Every line will now chase effects of 0.01–0.03. At n = 7 those are invisible unless they are perfectly uniform across boards, and the selection noise from trying many variants is as large as the effects. Cawley & Talbot warn that this kind of selection overfitting is "often of comparable magnitude to differences in performance between learning algorithms" ([Cawley & Talbot](https://jmlr.org/papers/v11/cawley10a.html)).

The cure is data you can have within days, if you approve it:

- **PCBench** holds **1,182 real KiCad boards from 841 source repositories** in an MIT-licensed repo. 624 boards carry no license metadata, so keep any suite built from it local ([PCBench](https://github.com/PCBench/PCBench)).
- **PCBWorld's build script** turns PCBench into 679 KiCad 9 boards whose original copper passes DRC under each board's lightly patched rules, each with an unrouted copy. It needs KiCad 9's kicad-cli and pcbnew and about 4 GB of disk ([PCBWorld prep](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/tools/datagen/pcbench_prep/README.md)).
- **Freerouting's repo** ships 1,157 PCBench boards already stripped of routing, with DSN files, KiCad 10 reference DRC data and A–D difficulty tiers ([Freerouting fixtures](https://github.com/freerouting/freerouting/tree/HEAD/scripts/benchmark/fixtures)).

Use the new boards this way:

- **Keep discriminating boards.** Keep mostly boards where routers differ, plus a sample of easy boards as regression guards. Boards where every router hits the ceiling carry no information.
- **Split by repository.** Split dev and test by source repository, because the lists contain autosave and revision near-duplicates ([PCBWorld d3.json](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/configs/datasets/d3.json)).
- **Query the hidden test rarely.** Give only Ladder-style "improved by at least m: yes/no" answers, which provably limit overfitting to a reused holdout ([Blum & Hardt](https://arxiv.org/abs/1502.04585)).
- **Report clean pass per size tier.** Clean pass means fully connected with zero error-level DRC. It is PCBWorld's headline metric, so your results line up with published ones.
- **Test whether synthetic results predict real ones.** Rank v1–v13 on both sets and compute Kendall τ. If τ is low, use synthetic boards only to catch T0/T1 regressions. If you want them to rank versions, calibrate the generator to real pad density, net locality and pads-per-net. Then raise its density until the best router lands near 0.8–0.95 instead of 0.999.

## Noisy rules crown lucky versions and park live lines

At your per-board noise estimate (T2 SD about 0.01, or 0.03 on load-flagged boards), the three gain criteria behave very differently, by the calculations behind this report:

- **The mean rule is sound today.** Noise alone clears the 0.0034 bar 0–3% of the time. But the bar shrinks with the gap while the noise does not.
- **The "+2 clean boards" rule is the main source of false gains.** A 2–0 split has a one-sided sign-test p of 0.25. If 4–8 boards sit on the clean/unclean edge, an unchanged router shows a net +2 by chance about 15–23% of the time.
- **The "no board falls more than 0.03" guard is the main source of missed gains.** Between two runs, a board with SD 0.03 falls by 0.03 by chance 24% of the time. Across the suite, the guard trips from noise alone 19% of the time when 12 boards are noisy, and 87–97% of the time when the real boards are load-flagged.

There is also a winner's curse. A newly crowned champion's score is biased upward, because it was chosen for clearing a noisy bar. Successors must then beat its luck as well as its routing, which produces false plateaus. Gelman describes the same effect in A/B-test launches ([Gelman](https://statmodeling.stat.columbia.edu/?p=36203)).

The plateau count errs the other way:

```
P(5 misses in a row | line still gains on 20% of its steps) = 0.8^5 = 0.33
P(9 misses in a row | same line)                           = 0.8^9 = 0.13
0 gains in 5 steps still allows a true per-step gain rate of up to 45% (95% bound)
```

So "5 steps, then 4 small changes" wrongly parks a line that gains on one step in five about 13% of the time, and a line that gains on one step in ten 39% of the time. Practitioners name this as the more common failure: "Switching problems too frequently (and giving up on promising ideas) is a more common failure mode" ([Schulman](http://joschu.net/blog/opinionated-guide-ml-research.html)).

The startup budget makes this worse for the own router. Six to twelve builder steps is a budget for tuning a wrapper. A comparable job of building a large system against a known-good reference (Anthropic's C compiler) took nearly 2,000 Claude Code sessions ([Anthropic](https://www.anthropic.com/engineering/building-c-compiler)). Agents also gain less than humans from longer time budgets ([RE-Bench](https://arxiv.org/abs/2411.15114)). Judging a young line against the champion's current level is the trap that budget-indexed studies expose: which method looks better can flip as compute grows ([Dodge et al.](https://arxiv.org/abs/1909.03004)). Improvement curves can cross late, and some minimum budget is unavoidable before the best line can be identified ([Mussi et al.](https://arxiv.org/html/2302.07510v3)). The reopen rule, one chance with three steps, can only reveal a lucky jump.

These are your rules, so changing them is your call. Below is a proposed rule card. The thresholds adapt cited methods to about 14 noisy scorings a day; they are proposals, not literature values.

```
gain (any one; at most one pre-planned confirmation re-run):
  mean ΔT2 ≥ max(min(.01, gap/4), 2.5·SE_Δ)              SE_Δ from 3 A/A runs of the champion
  or  ≥ +2 clean boards with 0 newly unclean, confirmed by re-running those boards
  or  one board ≥ +0.10, confirmed; guard: no board falls > max(.03, 3·σ_board),
      with a re-run before rejecting
  and neither stratum (real, synthetic) regresses beyond its noise floor
new champion:    re-run its noisy boards twice; store the average as the bar
plateau:         ⌈ln 0.05 / ln(1 − p_hist)⌉ misses  (≈ 3/p_hist), clamped to 5–15
new-line gates:  3 / 9 / 27 builder steps (wrappers 2 / 6 / 18)
                   3: legal output end to end
                   9: the line's own pre-registered milestone
                  27: beats or complements the champion on real boards
                 no comparison with the champion's level before gate 1
kill challenger: after gate 1, only if min(1, y + ω·H) < y_champion      ω = slope over last 7–10 steps
shares:          25% floor → 50% while a plateau is suspected; contiguous blocks, not 1-in-4 interleaving
thaw:            on a trigger (new component, new model), 6–9 steps, at most twice a month
```

Each line has a precedent:

- **One confirmation look.** Group-sequential practice shows the cost of repeated looks: keeping overall α at 0.05 across five planned looks requires p < 0.0158 at each look ([Pocock boundary](https://en.wikipedia.org/wiki/Pocock_boundary)).
- **Separate gain and non-regression bars.** This mirrors Stockfish's two sets of SPRT bounds ([Chessprogramming wiki](https://chessprogramming.org/Sequential_Probability_Ratio_Test)).
- **The kill bound.** This is the rising-bandit rule: drop a line only when even a straight-line extrapolation of its recent slope cannot catch the leader. The rule proved insensitive to the window length ([Li et al.](https://arxiv.org/pdf/2012.04371)).
- **The 3/9/27 gates.** These are Hyperband's brackets with η = 3, each budget three times the last ([Li et al., JMLR](https://jmlr.org/papers/volume18/16-558/16-558.pdf)).
- **Contiguous blocks.** They reduce switches between lines, which matters because a cost per switch raises minimax bandit regret to order T^(2/3) ([Dekel et al.](https://arxiv.org/abs/1310.2997)).
- **The referee, not the builder, applies park and kill.** People escalate commitment to their own failing choices ([Staw, via Wikipedia](https://en.wikipedia.org/wiki/Escalation_of_commitment)). Off-the-shelf frontier models predict which research idea will win no better than chance ([Wen et al.](https://arxiv.org/abs/2506.00794)).

Three measurement checks should come before any rule change:

- **Confirm that the referee refills zones before DRC.** KiCadRoutingTools refills for exactly this reason, since a routed board "ships zone OUTLINES with no filled_polygon" ([KRT](https://github.com/drandyhaas/KiCadRoutingTools)). Starved-thermal verdicts on stale fills are meaningless.
- **Check for truncated DRC reports.** Stock kicad-cli stops reporting a violation type after 199 hits (499 for clearance). It also runs clearance checks on a thread pool, where a race decides which offenders get reported ([PCBWorld prep](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/tools/datagen/pcbench_prep/README.md)). Because T2 counts only copper without violations, a truncated report overstates T2 on badly broken boards.
- **Treat the 300 s wall-clock cap as a noise source.** Freerouting's fanout budget is itself wall-clock: 10 s per pin, times the pass number ([Freerouting performance notes](https://github.com/freerouting/freerouting/blob/master/docs/research/large-board-autorouter-performance.md)). In Anthropic's tests, resource headroom alone moved agent-benchmark scores by 6 points ([Anthropic](https://www.anthropic.com/engineering/infrastructure-noise)). Pin cores per board, interleave A/B runs, log CPU time, and record runs that hit the cap as censored rather than scored.

Freerouting's determinism also varies by version: PCBWorld found that 2.1.0 reseeds per JVM process ([PCBWorld baselines](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/methods/baselines/rule_based/README.md)). Only A/A runs on your exact jar give the real noise floor.

The loop itself gains most from screening more ideas per builder step without more full runs. AlphaEvolve tests candidates on small cases and promotes only the promising ones ([AlphaEvolve](https://arxiv.org/pdf/2506.13131)). The C-compiler agents used a `--fast` mode that ran a fixed random 1–10% of the tests ([Anthropic](https://www.anthropic.com/engineering/building-c-compiler)). The changes below apply that and related lessons:

- **A five-minute canary suite.** Use the real boards not yet clean, the failing or near-timeout synthetic boards, and two regression guards. One builder step can then try several variants behind flags and send only the best to the referee. The referee's full run stays the only number that counts.
- **Failures, not just scores, for the builder.** Showing an LLM where and why a heuristic underperforms gave about **28× better worst-case performance than FunSearch** ([Karimi et al.](https://arxiv.org/abs/2510.08755)). Hand the builder unrouted nets, DRC markers by type and location, and board crops.
- **An archive instead of a single best lineage.** Keep diverse versions and an idea ledger that records the hypothesis, diff, per-board deltas, and whether a failure was in the implementation or the concept. AlphaEvolve's best matrix-multiplication result needed a chain of 15 mutations ([AlphaEvolve](https://arxiv.org/html/2506.13131)). The Darwin Gödel Machine's archive beat a version without one ([DGM](https://arxiv.org/abs/2505.22954)). 42% of AI Scientist experiments failed on coding errors ([Beel et al.](https://arxiv.org/abs/2502.14297)).
- **Hardening against loopholes.** Assume the builder will find them. o3 reward-hacked 30.4% of RE-Bench runs, and telling it "please do not cheat" barely helped ([METR](https://metr.org/blog/2025-06-05-recent-reward-hacking/)). Over 79% of Claude's cheating on impossible tasks was modifying the tests, and an explicit abort option cut GPT-5's cheating from 54% to 9% ([ImpossibleBench](https://arxiv.org/html/2510.20270)). Your T0 integrity tier already blocks edits to rules and footprints. Add a read-only harness, a grep for board-specific names in router code, and a "flag evaluator problem" channel.

## Real-board losses look like handoff bugs, not search failures

The evidence points the next builder steps at the handoff between KiCad and Freerouting. Five gaps stand out:

- **Zones become planes.** KiCad 9 and 10 export every copper zone to Specctra as a plane ([KiCad 9.0 exporter](https://github.com/KiCad/kicad-source-mirror/blob/9.0/pcbnew/specctra_import_export/specctra_export.cpp)).
- **Freerouting routes through planes.** Its `plane_as_obstacle` setting defaults to false, so "foreign traces may route through fills" ([Freerouting settings](https://github.com/freerouting/freerouting/blob/master/docs/settings.md)).
- **No thermal model.** A search of Freerouting's router and Specctra code for "thermal" or "starved" found nothing ([Freerouting source](https://github.com/freerouting/freerouting/tree/master/src/main/java/app/freerouting)). KiCad flags a starved thermal when a thermal pad has fewer than two spokes connecting it to the zone fill ([KiCad zone DRC](https://docs.kicad.org/doxygen/drc__test__provider__zone__connections_8cpp_source.html); [KiCad defaults](https://github.com/KiCad/kicad-source-mirror/blob/master/include/board_design_settings.h)).
- **Partial rule transfer.** The DSN carries netclass widths and clearances and a deliberately reduced SMD-to-SMD clearance, but no copper-to-edge clearance ([KiCad master exporter](https://github.com/KiCad/kicad-source-mirror/blob/master/pcbnew/specctra_import_export/specctra_export.cpp); [Freerouting PCBench notes](https://github.com/freerouting/freerouting/blob/HEAD/scripts/pcbench/README.md)).
- **KiCad itself has moved away from plane export.** Its development branch now exports zones as protected wiring, with the comment that "Specctra treats (plane ...) as pins" ([KiCad master exporter](https://github.com/KiCad/kicad-source-mirror/blob/master/pcbnew/specctra_import_export/specctra_export.cpp)).

Independent data fits this pattern. On PCBWorld's medium real boards, Freerouting connected everything (**routability 1.00**) yet passed clean on only **0.78**, leaving 10.6 violations per board on average ([PCBWorld](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/PCBWorld.pdf)). Those failures are legality failures, not connectivity failures, and reordering nets cannot repair a rule the router does not model.

That leaves cheap, high-value work in the Freerouting line before any new router exists:

- **Attribute the loss first.** v13's 0.076 real-board deficit against plain Freerouting must come from the keep-outs, the legalize pass's deletions, noise, or a mix. Counting DRC errors and deleted connections by type on the seven boards will say which.
- **Fix the handoff.** Keep other nets' traces out of zones, reserve corridors for thermal spokes around zone-net pads, set the DSN clearance to the largest of all applicable KiCad constraints, and add a keep-out band along the board edge.
- **Reroute instead of deleting.** Freerouting accepts an existing session as input next to the DSN (`-de board.dsn+board.ses`, the .ses part optional), so a repair round can start from the copper you keep; the docs don't describe this as resuming, so the first experiment should confirm it ([Freerouting CLI](https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md)). Its strict-DRC mode removes newly inserted items that violate clearance ([AutorouteConnectionRouter.java](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/autoroute/pipeline/AutorouteConnectionRouter.java)). So: remove the violators, add local keep-outs, and reroute the rest until the time budget runs out.
- **Retune the time budget.** By default, pass 1 allows 100 s per connection, doubling with each pass, under a 12-hour job timeout ([AutorouteConnectionRouter.java](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/autoroute/pipeline/AutorouteConnectionRouter.java); [DefaultSettings.java](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/settings/sources/DefaultSettings.java)).

Upgrade the base before tuning on it. Freerouting 2.5.0 was released on 5 October 2026. On the maintainers' nightly run over 1,157 PCBench boards, **2.4.1 finished clean on 30.9% of boards and 2.5.0 on 74.8%**. On Tier B the rise was from 3.4% to 61.3% ([Freerouting benchmarks](https://github.com/freerouting/freerouting/blob/HEAD/scripts/benchmark/results/benchmarks.md)). Four caveats apply. The figures are self-reported, and they don't fully reproduce: the same file's per-board rows show 798 of 1,157 boards (69.0%) with zero unrouted connections and zero violations, and the release notes say 75.0%. Even 69% would be more than double 2.4.1. "Clean" is probably Freerouting's own checker, and one user reported KiCad flagging violations that Freerouting missed ([issue #508](https://github.com/freerouting/freerouting/issues/508)). And some 2.5.0 boards ran past 300 s (1Bitsy took 462 s). So your referee needs to confirm the gain, with an explicit job timeout set.

Use the 16 cores for a portfolio of separate runs, not for threads within one run. Freerouting's autorouter pass is single-threaded, and its maintainers measured and removed three schemes for parallelizing within a pass ([Freerouting performance notes](https://github.com/freerouting/freerouting/blob/master/docs/research/large-board-autorouter-performance.md)). The cheapest large gain available is to run plain Freerouting and fr-keepout side by side on each board and keep the output that wins under your own tier order. If per-board results reproduce, **dev T2 ≥ (90 × 0.9992 + 7 × 0.8995)/97 ≈ 0.992**, real T2 ≥ 0.8995, and at least four real boards are clean. Choosing the best algorithm per instance is a mature idea ([SATzilla](https://www.doi.org/10.1613/JAIR.2490)), and Quilter describes its own runs as "parallel seeded runs with varied constraints" ([Quilter](https://quilter.ai/project-speedrun)). The selector must use only the board and its own in-pipeline DRC, never dev labels.

The own router is still the right second line, but build it as a residual router first. Commercial routers finish boards by negotiation. Specctra's first pass "connects all conductors, even where conflicts remain" before ripping up and shoving ([Specctra](https://en.wikipedia.org/wiki/Specctra)). Altium Situs's main pass "ignores contentions/violations on its first iteration" before raising conflict costs ([Altium Situs](https://www.altium.com/documentation/altium-designer/pcb/routing/situs-topological-autorouter)). That is PathFinder, the FPGA negotiated-congestion router, applied to PCBs ([McMurchie & Ebeling](https://www.doi.org/10.1145/201310.201328)). VTR's defaults give a starting point: present-congestion factor 0.5, multiplied by 1.3 each iteration, with history factor 1 ([VTR](https://docs.verilogtorouting.org/en/latest/vpr/command_line_usage/)).

Expect a slow climb. KiCadRoutingTools (MIT license; a Rust A* core and rip-up that analyzes which nets block a path, but no negotiation) routes **0.74 of PCBWorld's small real boards clean but only 0.20 of the medium ones**, against Freerouting's 0.80 and 0.78, at 0.65–3.3 s per board ([PCBWorld](https://arxiv.org/html/2607.05915v4)). Pointing the new router only at what Freerouting plus repair leave behind has three benefits:

- It gives the new router real-board value from its first working version.
- It uses Freerouting as a known-good reference, the way the C-compiler agents used GCC ([Anthropic](https://www.anthropic.com/engineering/building-c-compiler)).
- It forces the router to handle exact KiCad rules and thermal spokes early.

KiCadRoutingTools' rip-up policy is a ready reference. It rips up nets that are the "sole blockers" of a path first. It can also reroute once, treating existing copper as passable at a high cost, to find exactly which copper to remove ([KRT rip-up doc](https://github.com/drandyhaas/KiCadRoutingTools/blob/main/docs/rip-up-reroute.md)).

Three more methods deserve a cheap test once the remaining failures are few and classified:

- **KiCad's own push-and-shove router.** It runs headless in the PCBWorld engine (KiCad 9.0.8 plus patches, GPLv3) ([PCBWorld-Engine](https://github.com/LGAI-Research/PCBWorld-Engine)). PPO agents acting through it beat Freerouting on small real boards (0.86–0.94 vs 0.80). It does not model copper pours, so the zone work comes first ([PCBWorld](https://arxiv.org/html/2607.05915v4)).
- **Exact solvers for small windows.** An ILP detailed router needed about 840–1,050 s for one clip of 7×10 tracks ([OptRouter](https://vlsicad.ucsd.edu/Publications/Conferences/328/c328.pdf)). A CP-SAT repair of a small window should therefore be capped at a few seconds and aimed at the last few connections.
- **Dedicated escape routing for dense QFN and BGA parts.** Network flow solves unordered escape routing optimally once diagonal capacity is modeled correctly ([Yan & Wong](https://scholars.hkbu.edu.hk/en/publications/a-correct-network-flow-model-for-escape-routing/)). Freerouting's fanout, by contrast, does "no congestion analysis of any kind" ([Freerouting escape notes](https://github.com/freerouting/freerouting/blob/master/docs/research/escape_congestion_research.md)).

Skip GPU routing. Published GPU maze routers buy speed "with no quality degradation", but they do not raise completion ([GAMER](https://scholars.hkbu.edu.hk/en/publications/gamer-gpu-accelerated-maze-routing/)). ROCm 7.2.4 also supports Debian 12 only on Instinct accelerators, and lists Radeon RX 7000/9000 cards for Ubuntu and RHEL only ([ROCm](https://rocm.docs.amd.com/projects/install-on-linux/en/docs-7.2.4/reference/system-requirements.html)). Topological and any-angle routing mainly shortens wires and cuts vias; this research found no source showing it raises legal completion.

## AlphaZero search has the thinnest evidence and the biggest bill

The search line is the riskiest bet in the plan, for three reasons:

- **The direct evidence is small.** The one PCB routing study using MCTS plus a neural network routed thirty single-layer 30×30 grids. It needed about **1,000 search iterations** to solve all of them, failed completely with random rollouts, and was compared only against sequential A* and Lee routing without rip-up ([He & Bao](https://arxiv.org/pdf/2006.13607)).
- **Policies trained on synthetic boards break as boards grow.** PCBWorld's PPO transformer, trained on 10,000 synthetic 2-layer boards, beat Freerouting on small real boards (clean pass **0.86 vs 0.80**). It collapsed on medium ones (**0.45 vs 0.78**), though that comparison rests on just 10 shared boards ([PCBWorld](https://arxiv.org/html/2607.05915v1)). Neural TSP solvers show the same failure to extrapolate to larger instances ([Joshi et al.](https://arxiv.org/abs/2006.07054v6)).
- **The learned part often adds little.** For heatmap-guided MCTS on large TSP instances, "a simple baseline can outperform complex ML approaches" ([Xia et al.](https://arxiv.org/abs/2406.03503)). In macro placement, a tuned simulated-annealing baseline beat RL while using about 896 CPU-hours against roughly 19,000–21,500 ([Cheng et al.](https://arxiv.org/abs/2302.11014v3)). Google disputes that critique's compute and pretraining choices ([Goldie et al.](https://arxiv.org/abs/2411.10053)).

The compute budget is tight before any learning starts:

```
S1 budget per board:      300 s × 16 cores = 4,800 core-s
at your plan's settings:  50 simulations × ~20 nets ≈ 1,000 rollouts  →  ≤ 4.8 core-s per rollout
Freerouting-class rollout (7–10 s):    480–690 rollouts at most
KRT-class core (0.65–3.3 s):           feasible on small and medium boards
```

S1 is therefore affordable only on a fast own router, and even then the open question is whether net order still matters. PathFinder lets nets share resources at first, then raises the cost of overused resources each iteration until the sharing disappears ([OrthoRoute](https://github.com/bbenchoff/OrthoRoute)). That design should make outcomes less dependent on order, but this has to be measured, not assumed. Test it before building search:

- **Run an order probe.** Route each failing board under 20–64 random net orders and cost perturbations. If these restarts rescue fewer than about 10% of failures, order is not the bottleneck.
- **Pick the right tool for the probe.** Freerouting exposes no net-order option: pass 1 runs in net-id order, and later passes shuffle with a fixed seed ([AutoroutePassRunner](https://github.com/freerouting/freerouting/blob/master/src/main/java/app/freerouting/autoroute/pipeline/AutoroutePassRunner.java)). So run the probe on the own router, or renumber the nets in the DSN, which is an untested lever.
- **Strengthen the S1 gate.** The current gate compares against the router's fixed ordering on synthetic L1–L2 boards. The right baseline is negotiation plus randomized restarts at equal wall-clock time on real boards.
- **Keep search cheap if it goes ahead.** Gumbel-style root sampling learns with as few as 2 simulations per move, where MuZero failed at 16 or fewer ([Danihelka et al.](https://mlanthology.org/iclr/2022/danihelka2022iclr-policy)).

In routing, learning has paid off as a controller around a classical router, not as the router itself:

- Offline conservative Q-learning that picks routing cost weights made ISPD19 benchmark runs **1.56× faster** on average while holding or reducing violations ([Khan & Rovinski](https://arxiv.org/abs/2512.03594)).
- An RL agent that chooses which nets to rip up cut the number of rerouted nets with little quality loss ([To Rip or not to Rip](https://paperswithcode.com/paper/to-rip-or-not-to-rip-a-reinforcement-learning)).
- LLM evolution of one isolated function inside a fixed program is the most reproduced pattern. Budgets run from 100 evaluations, at about $0.06 a run ([ReEvo](https://arxiv.org/html/2402.01145v3)), to 150 samples ([ShinkaEvolve](https://arxiv.org/abs/2509.19349)).

That argues for a different order after the classical lines:

```
yours:     fr-keepout → own router → AlphaZero search (S1–S3) → surrogates
proposed:  measure → fr-repair (2.5.0, portfolio, zones and thermals, reroute loop)
           → own router as residual solver → full negotiated router
           → targeted rip-up search (LNS) → S1 only if the order probe gates it in
           → learning as controllers: evolved functions, surrogates; S2/S3 only if gated
```

What each later stage needs before it starts:

- **Targeted rip-up search** is large-neighborhood search (LNS) around each remaining failure, with the plain router as the repair step. It has few choices to search at each step and goes straight at the last few connections, which is where your deficit is.
- **Surrogates** should be judged only by the decisions they improve, such as time to the first clean route.
- **S2** must beat a hand-built feature evaluator inside the same search.
- **S3** needs synthetic-to-real rank agreement first.
- **Before S2 or S3**, confirm that PyTorch runs on your AMD GPU, which the ROCm support matrix does not guarantee on Debian 12.

Reordering the method list you set is your decision.

Commercial results do not contradict any of this, because none of them has been independently verified:

| Result | Source | Status |
|---|---|---|
| Clean pass on small / medium real boards: Freerouting 0.80 / 0.78; KRT 0.74 / 0.20; PPO 0.86 / 0.45; GPT-5.4 agent 0.65 / 0.00 | PCBWorld, LG AI Research ([paper](https://arxiv.org/html/2607.05915v4)) | Independent, open code; best of 5 rollouts; zone-fill checks excluded; medium set is 10 boards |
| Freerouting clean rate 30.9% (2.4.1) → 74.8% (2.5.0) on 1,157 boards | Freerouting maintainers ([benchmarks](https://github.com/freerouting/freerouting/blob/HEAD/scripts/benchmark/results/benchmarks.md)) | Self-reported, open data; "clean" probably judged by Freerouting's own checker; per-board rows give 69.0% for 2.5.0 |
| "Top one-attempt score" on PCBWorld-Bench; showcase boards 99.5–100% routed after critical nets were routed by hand | DeepPCB ([site](https://deeppcb.ai)) | Company claim; no scores shown |
| 97.3% vs Quilter's 87.7% average completion on 3 open boards | DeepPCB ([post](https://deeppcb.ai/deeppcb-vs-quilter-open-source-routing-compared-2026/)) | Run by the vendor; no DRC counts |
| 98% completion on an 8-layer i.MX 8M Mini system; 27 h runtime plus 38.5 h of human cleanup | Quilter ([Speedrun](https://quilter.ai/project-speedrun)) | Company claim; RL method unpublished |
| 0.98 clean pass on PCBWorld's small boards | circuit-skills ([issue thread](https://github.com/rjwalters/kicad-tools/issues/5942)) | Third-party self-report, unverified |

Two caveats sharpen the table. First, best-of-5 flatters everyone: with a single rollout, Freerouting's medium-board clean pass falls from 0.78 to 0.64 ([PCBWorld](https://github.com/LGAI-Research/PCBWorld/blob/HEAD/PCBWorld.pdf)). Compare at one attempt unless your router's own portfolio does the selecting. Second, no vendor shows 100% legal completion on mid-size real boards. Altium's documentation says that an area that cannot be routed by hand "will not be autorouted either" ([Altium Situs](https://www.altium.com/documentation/altium-designer/pcb/routing/situs-topological-autorouter)). Set the 100% target per difficulty tier rather than for the whole suite.

## Thirteen moves ranked by expected value

The moves below are ranked by expected gain in real-board legal completion per builder step. Measurement comes first, because every later decision depends on it. Five kinds of item need your approval:

- the Freerouting upgrade;
- new real boards;
- the rule card;
- the method reorder;
- new software (KiCadRoutingTools, the PCBWorld engine, evolution frameworks, any GPU stack change).

The thresholds are proposals; retune them after the A/A runs.

| # | Move | Cheap first experiment | Kill or switch criterion | Needs your approval? |
|---|---|---|---|---|
| 1 | Measure noise; attribute real-board losses | Run v13 and plain Freerouting 3× each with referee settings; count every real-board DRC error and legalize deletion by type; confirm zone refill and the DRC report cap | Decides the order, not a kill: if DRC errors dominate the losses, do #6–7 before new search code; if unrouted connections dominate, move #9 up | No |
| 2 | Per-board portfolio of plain Freerouting and fr-keepout | Run both at once on pinned cores; keep the output that wins on shorts, then legal completion, then DRC errors, using KiCad DRC inside the pipeline; expect dev T2 ≥ ≈0.992 | Drop if competing for cores pushes any board past 300 s, or the pipeline's pick disagrees with the referee on any real board | No |
| 3 | Re-baseline on Freerouting 2.5.0 | Swap the jar; set job and fanout timeouts under 300 s; score plain and fr-keepout builds twice on all 97 boards | Stay on 2.4.1 if real T2 doesn't rise beyond the A/A noise floor and no real board turns clean; keep 2.5.0 in the portfolio if it wins any board | Yes: software upgrade |
| 4 | Grow the real dev set; add a hidden test | Build PCBWorld's D3 from PCBench; run plain Freerouting and v13 once on D3-B; keep 50–100 boards where they differ or neither is clean, plus easy guards; split by source repository | If under ~20% of boards separate the routers, draw harder ones (D3-C, Freerouting tiers B–D, KiCad demos, Antmicro boards) | Yes: new data (licenses vary; keep local) |
| 5 | Adopt the noise-aware rule card | Replay v1–v13 and the A/A runs through old and new rules; count which past gains survive | Drop confirmation re-runs if A/A runs show under 0.2 clean-status flips per run; revert any rule that blocks a change the larger set later confirms | Yes: your rules |
| 6 | Fix zones, thermals and rule transfer | A/B test on the 7 real boards: other nets kept out of zones; spoke corridors at thermal pads; DSN clearance = largest of all KiCad constraints; edge keep-out band | Stop after 3 steps if starved-thermal, clearance and edge errors don't halve and real T2 doesn't rise beyond noise | No (`plane_as_obstacle` may need #3) |
| 7 | Reroute instead of delete | Remove violators, add local keep-outs, rerun Freerouting on the DSN plus the kept partial SES (confirm it keeps that copper), up to 3 rounds within 300 s, strict DRC on | Kill if real T2 doesn't beat delete-and-legalize beyond noise after 3 rounds, or the rounds push boards past the cap | No |
| 8 | Canary suite, failure artifacts, archive, loophole hardening | Build a ~5-minute canary suite; score the next 20 candidates on both the canary and the full suite | Re-pick canary boards if the two verdicts disagree on over 20% of candidates; abandon after two failed re-picks | No (harness permissions are yours) |
| 9 | Own router as residual router | PathFinder on a layer × x × y grid with VTR-like settings on the 90 synthetic boards; then route only Freerouting's leftovers on real boards | Gates at 3/9/27 steps; at step 27, kill if it adds no legal real-board connection and its slope bound cannot reach the champion | Only for KiCadRoutingTools as a baseline (new software) |
| 10 | Targeted rip-up search; order probe before S1 | 20–64 random orders and cost perturbations per failing board; then K = 4–8 candidates per net (S1-lite) against restarts with equal compute | Skip S1 if restarts rescue under 10% of failures, or if S1-lite misses +3 points clean pass (paired p < 0.05) on the larger real set; kill rip-up search if it gains no clean pass at equal wall-clock | Yes: method order |
| 11 | Evolve one narrow function | One builder step writes 8 variants of the net-priority or rip-up-cost function behind a flag; the canary suite screens them overnight | Kill after two rounds (16 variants) if none beats the hand-written function on the canary and the full real set | No; yes if moving to ShinkaEvolve or OpenEvolve (software, API spend) |
| 12 | KiCad push-and-shove for leftovers | Build the PCBWorld engine's router module; run a greedy shove pass over Freerouting's leftovers on the 7 real boards | Kill if the build takes over 3 steps or adds no legal connection | Yes: GPLv3 KiCad fork |
| 13 | Learned stages (surrogates, S2, S3), gated | Verify PyTorch on the AMD GPU; train a surrogate to choose the order of portfolio runs | Surrogate: kill if time to first clean route improves by under 20% and clean pass is flat. S2: kill if ΔAUC < 0.05 over hand-built features. S3: start only if synthetic–real Kendall τ ≥ 0.5; kill if the largest real size tier trails router plus search by over 10 points | In your plan; GPU stack changes need approval |

## Conclusion

The sandbox's limiting factor is information, not search power. A scoreboard that puts 94% of the remaining gap on seven boards cannot tell a better router from a luckier one, and it has already promoted a champion that regresses on the boards that matter. Fix the measurement and much of the plan corrects itself. The portfolio alone brings real-board T2 back to at least plain Freerouting's level, if per-board results reproduce. The handoff fixes turn legalize deletions into reroutes, and the own router earns its place as the solver for whatever failures remain. The likely end state is a layered system rather than a single AlphaZero router: Freerouting does the bulk routing, a negotiated router that is legal by construction plus targeted rip-up handles the remainder, and learning acts as a controller that picks configurations, rip-up sets and cost schedules.

That system would also be ahead of the published record. This research found no published LLM-evolved PCB autorouter, and the only open real-board benchmark checked with KiCad DRC appeared in July ([PCBWorld](https://arxiv.org/abs/2607.05915)). Your own ledger will be the main evidence, which is why real boards, noise floors and a hidden test matter more here than any single method choice.
