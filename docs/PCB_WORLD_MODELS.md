# World models, model-based RL and AlphaZero-style search for PCB routing: a decision note

Written October 2026 for this sandbox's lead, Trainer and Methods roles. It complements
PCB_ROUTING_REFERENCE.md §6.4–6.7 (hybrids, imitation, RL, search). Claims marked [verified Oct 2026] were
checked against the cited source when this note was written.

Update 2026-10-08: the strategy review (docs/PCB_STRATEGY_REVIEW.md) put targeted rip-up search ahead of the
search below and gates S1 on an order probe: restarts with random net orders must rescue at least 10% of the
failures first (program.md, "Method direction").
Kit 7.1: the search now covers placement and rip-up moves as well as net order, inside one joint search over a
placed and routed board (docs/PCB_END_TO_END.md §2 and §5).

## 0. Verdict (read this first)

- **Don't build a learned dynamics model of routing as the main approach.** World models (Dreamer, MuZero,
  TD-MPC2) learn how an environment reacts because the real one is unknown, slow or costly to try things in.
  A router's environment is exact, deterministic geometry: the effect of adding a track or via can be computed
  exactly. A learned copy of it can only be less accurate, and its errors pile up over the thousands of
  actions a board takes.
- **Keep the control-loop idea, minus the learned dynamics.** Model-predictive control (plan a short horizon
  with a model, apply the first action, re-plan) fits routing well when the model is the exact engine and the
  learned part is the *cost-to-go*: a value network that predicts how routable the rest of the board is from a
  partial state. That is AlphaZero-style search with a perfect simulator, and the part of a world model that
  "understands the effects of its actions".
- **Learn models of the slow outcomes, not of the geometry.** Freerouting runs, KiCad DRC, zone refill and
  full suite runs cost seconds to hours. Fast learned predictors of their results (congestion and DRC
  hotspots, per-board outcome of a router configuration) save real compute and guide search.
- **Build AlphaZero-style search over routing order after M1 (§3.4).** It needs no external dataset: it
  generates its own training data by routing generated boards, and the referee's score is the win/loss
  signal. The cost is compute, which stays small if the search decides at the level of nets ("which net
  next, along which of a few candidate paths"), not individual track segments. The human asked for this
  direction: it is the "search" line in program.md's Method direction, run under its plateau and pivot rules
  (ledger: comms/plans/methods.md).
- **Revisit a learned latent model only on a trigger (§4):** when an exact engine step becomes too slow for
  the lookahead the search needs. Even then the real engine executes and checks every committed action.
- **Now (milestone M1):** nothing to build. One cheap habit pays later: keep every KiCad DRC JSON and
  per-board result the referee produces, tagged with evaluator release and router version (§5, E0).

## 1. What "world model" means in the literature

- **World Models** (Ha & Schmidhuber 2018): a VAE compresses observations, an RNN predicts the next latent
  state, a small controller is trained inside the model's "dream".
- **Dreamer / DreamerV3** (Hafner et al.; Nature 2025): learns a latent model of the environment and trains an
  actor-critic on imagined rollouts. One configuration "outperforms specialized methods across over 150
  diverse tasks", and it was the first algorithm to collect diamonds in Minecraft from scratch without human
  data or curricula. [verified Oct 2026]
- **MuZero** (Schrittwieser et al.; Nature 2020): learns a model that predicts only reward, value and policy
  (not observations) and plans with MCTS in its latent space. In Go, chess and shogi it matched AlphaZero,
  which was given the rules: its contribution was not needing them, not out-planning a perfect simulator.
  Follow-ups: Sampled MuZero (large action spaces), Stochastic MuZero (chance
  events), Gumbel MuZero/AlphaZero (good policy targets with few simulations), EfficientZero and
  EfficientZero V2 (ICML 2024; sample efficiency when real interactions are scarce). [verified Oct 2026]
- **Value equivalence** (Grimm et al., NeurIPS 2020): a model only needs to reproduce the Bellman updates of
  the values and policies used for planning, not the full dynamics. This is the theoretical case for
  spending capacity on value prediction rather than on geometry. [verified Oct 2026]
- **TD-MPC / TD-MPC2** (Hansen et al., ICLR 2024): "local trajectory optimization in the latent space of a
  learned implicit (decoder-free) world model", with a learned value as the terminal cost; strong on 104
  continuous-control tasks; one 317M-parameter agent handled 80 tasks. This is model-predictive control with
  learned dynamics. [verified Oct 2026]
- **MBPO** (Janner et al., NeurIPS 2019, "When to trust your model"): model error compounds with rollout
  length; the practical fix is short model rollouts branched from real states. PETS (Chua et al. 2018) plans
  with an ensemble of probabilistic models to handle model uncertainty. [verified Oct 2026]

Where they win: unknown or expensive dynamics (robots, games without rules, pixels), few real interactions,
and tasks where approximate predictions are good enough because the controller re-plans constantly.

## 2. Why routing is a different case

| Property | Control and robotics | PCB routing in this sandbox |
|---|---|---|
| Dynamics known? | no, learned from data | yes: geometry, clearances, connectivity |
| Deterministic? | usually not | yes (except wall-clock cutoffs) |
| Cost of one real step | high (robot) or ms (simulator) | roughly µs–ms in a grid/A* engine, ms–tens of ms through KiCad PNS, seconds for a DRC run, seconds to minutes per Freerouting run |
| Horizon | 10²–10³ steps | 10³–10⁵ segment actions per board (fewer with segment-level actions) |
| Precision required | approximate is fine | exact: one short is a T1 failure, one clearance error a T3 error |
| Where consequences show | soon after the action | much later: a track that blocks a channel hurts nets routed hundreds of steps later |

Consequences:
1. **Exactness.** A learned model can predict "legal", but only the geometry engine and KiCad DRC can certify
   it. Every committed action and every reported number must come from the real engine and the evaluator
   (only Referee results count; see eval/PROTOCOL.md).
2. **Compounding error.** Long imagined rollouts drift (MBPO). Routing's important effects are long-range, which
   is exactly where unrolled learned dynamics are weakest and where a value function is strongest.
3. **No data advantage.** The engine generates unlimited exact transitions, so the model would learn what is
   already computable. Training it competes with the same GPU and the single runner slot.
4. **MuZero's headline result** is matching planning with the true rules, not clearly beating it.

## 3. The parts worth adopting

### 3.1 Receding-horizon planning with the exact engine and a learned cost-to-go (the control-loop idea)

- **Loop:** at each decision (next net, or next few segments), search a short horizon in the real engine
  (beam search, or MCTS with Gumbel action selection when simulations are few), score the leaves with a
  value network, commit the best first action, repeat. This is MPC with exact dynamics and a learned terminal
  cost, and AlphaZero/Expert Iteration when the network is retrained on the search's results.
- **Value target:** final legal completion (T2), with T1/T3 penalties, of the board when a reference router
  (the A*/PathFinder router once it exists, or Freerouting) finishes from this partial state. That label is
  exact and cheap to generate on synthetic L0–L2 boards.
- **Uses of the same value head:** leaf evaluation in search; critic initialization for PPO; the potential
  in potential-based reward shaping (PCB_ROUTING_REFERENCE.md §6.6 notes dense shaping was essential in
  PCBWorld).
- **Fair comparison:** compare search-augmented candidates with baselines at the same wall-clock budget per
  board (reference §9, trap 5).

### 3.2 Learned predictors of slow outcomes (surrogates)

- **Congestion and DRC-hotspot maps** (RouteNet-style, Xie et al. ICCAD 2018): a small U-Net from rasters of
  pads, obstacles and net demand to a heatmap of where unrouted connections and DRC errors end up. Uses: net
  ordering, global-route costs, deciding where to spend search budget, and triage of boards.
- **Per-board outcome of a router configuration:** board features (net count, pin density, layers, pitch)
  plus configuration (keep-outs, legalize passes, reroute gates, time cap) → predicted T2, T3 and runtime.
  Uses: choose which configuration to try per board (algorithm selection, reference §6.2), order the dev
  suite so likely regressions run first, prune hopeless variants before a multi-hour dev run. This fits the
  current fr-keepout work directly.
- **Rules for surrogates:** a surrogate's number is never a result; it only decides what to run. Tie each
  model to an evaluator release (e1 numbers are not e2 numbers) and retrain when the release changes. Split by
  board family, as for any dev/test split.

### 3.3 Where search and learned values meet the rest of the plan

The same value network serves §3.1 (receding-horizon planning), §3.4 (AlphaZero-style search) and RL
(critic initialization and shaping). Build it once, version it with the evaluator release it was trained
under, and let the referee score every search variant at equal time.

### 3.4 AlphaZero-style search over routing order (the plan after M1)

**Why data isn't the blocker.** AlphaGo (2016) started from about 30 million positions of human games;
AlphaZero (2018) used none: it learned from games it played against itself, given only the rules. Its cost
was compute (thousands of TPUs for Go, chess and shogi), not data. AlphaZero-style search has also solved
single-player combinatorial "games": AlphaTensor (matrix multiplication algorithms, Nature 2022) and AlphaDev
(sorting routines, Nature 2023). Routing a board is such a single-player game, and this sandbox has the two
things self-play needs:
- **unlimited, solvable problems:** the Generator's planted-solution boards (L0–L2 now, harder later), so
  every game has a known-feasible answer to aim for;
- **an exact, free referee:** connectivity, the geometry engine and KiCad DRC give the outcome of every game.
- **a teacher for the start:** the classical router (A*/PathFinder, or Freerouting) can label any position
  with its own choice, so the networks can be warm-started by imitation (DAgger) instead of from random play.
Real boards (GitHub, KiCad demos) are for dev and test, never needed for training volume.

**The game.**
- **State:** the board with the nets routed so far, the unrouted connections and a congestion map.
- **Action:** pick the next net, and one of K candidate paths for it (K ≈ 4–8, produced by the
  A*/PathFinder router with different cost settings and layer choices). Optionally later: rip up a named net.
  This is "where to route first and which way", decided per net, with the classical router doing the
  geometry, so every action is legal by construction.
- **Episode end:** every net attempted. **Outcome:** the project's lexicographic score turned into one number
  (T1 shorts and T0 integrity failures are game losses; then legal completion T2; then T3 errors; then
  quality), the same scalarization the referee documents.
- **Search:** MCTS with PUCT, or Gumbel action selection when simulations per move are few (32–64); leaves
  are scored by the value network, not by random rollouts; every simulated step uses the exact engine.
- **Networks:** one model with a policy head (scores for each candidate action) and a value head (predicted
  final outcome). Inputs: per-layer rasters (copper, pads by net, keep-outs, congestion) plus per-net
  features; a small CNN encoder with a set/graph network over nets; a few million parameters is plenty for
  L0–L2.

**Rough budget, to be measured in the first experiment.** With about 20 nets per L1–L2 board, 50 simulations
per decision and about 10 ms per simulated step (route one net, evaluate the network), one self-play board
takes about 10 s. Sixteen CPU worker processes then produce on the order of 5,000 boards (about 100,000
training positions) per hour, and the network trains on the GPU between batches. That is overnight-scale on
this PC, not data-center scale, because the decision problem is per net and boards start small.

**Stages and gates.** Each stage is a candidate the referee scores like any router.
1. **S1, no learning (with the own-router milestone):** MCTS over net order and candidate paths, with leaves
   scored by finishing the board with the plain router (a rollout). Gate: beats the router's fixed ordering
   heuristic at equal wall-clock on L1–L2 dev boards, by more than the noise floor.
2. **S2, learned value (learning milestone):** train the value head on S1's search results and the plain
   router's outcomes (Expert Iteration); replace rollouts with the value head. Gate: same quality as S1 in
   less time, or better quality at S1's time.
3. **S3, self-play loop:** policy and value retrained on their own search results, with a curriculum from L0
   to L2 and then L3; the current best network plays against its predecessor's results on the same boards.
   Gate: each new network beats the previous one on held-out board families; no T1 regressions ever.
4. **S4, wider actions:** add rip-up decisions and per-net layer assignment; then larger boards.

**Traps.** Overfitting to one generator family (hold families out); comparing search at a larger time budget
than the baseline; a value network that is accurate on small boards and overconfident on large ones
(calibrate per board size); GPU training starving the referee's runner slot.

### 3.5 What not to adopt

- Imagined rollouts as training data for the router policy (Dreamer-style) while the exact engine is
  available.
- Any path where a model's prediction replaces DRC or the integrity check, even as a shortcut for a "quick
  score". That is a reward-hacking route (reference §5.4).

## 4. When a learned latent model would become worth testing (revisit triggers)

Test one only if both hold:
1. A planning step needs many simulated engine steps per committed action (for example more than 100), and
2. one exact engine step costs enough that this blows the per-board time budget (for example more than
   10 ms per step through the KiCad IPC/PNS engine, against 300 s per board).

Then: a MuZero-family model (Sampled or Gumbel MuZero; EfficientZero V2 for sample efficiency) or a TD-MPC2-style
latent model for **short** lookahead only, branched from real states (MBPO's lesson), with the real engine
executing and checking every committed action. Gate before any further work: on held-out states, the model's
5-step predictions of legal/illegal and of connectivity change agree with the engine at least 99% of the time,
and search with the model beats search with the exact engine at equal wall-clock. If not, stop.

## 5. Experiments, in order, with gates

| Id | When | What | Gate (otherwise stop) |
|---|---|---|---|
| E0 | now | Referee keeps each scored board's KiCad DRC JSON, unconnected items and tier vector under runs/ with evaluator release, router version and suite | none: it is logging |
| E1 | data-pipeline milestone | congestion/hotspot U-Net trained on E0 data from all routers (synthetic and GitHub families kept apart) | AUC ≥ 0.8 for "this cell ends with an unconnected item or DRC error" on held-out families; used as a net-ordering prior it raises dev T2 by more than the noise floor (0.01) at equal time |
| E2 | any time after M1 | per-board outcome model for router configurations (gradient-boosted trees are enough) | Spearman ρ ≥ 0.7 between predicted and real per-board T2 on held-out families; the runner time it saves is measured, not assumed |
| E3 | own-router milestone, then learning milestone | the §3.4 stages S1 → S2 → S3 (search over net order and candidate paths; value head; self-play) | each stage's gate in §3.4; never a T1 regression |
| E4 | only on a §4 trigger | latent dynamics model for short lookahead | the §4 gate |

Each experiment gets a run card (registry/SCHEMA.md), one hypothesis and a fixed budget. Methods owns the
recipes, Trainer the code, Referee the numbers. E1 to E3 run as method lines ("search", "surrogates" in
program.md's Method direction): a stage's gate is that line's next milestone, and program.md's plateau and pivot
rules decide how long a line that misses it keeps its budget.

## 6. Practical notes for this machine

- **Tooling:** LightZero (PyTorch; AlphaZero, MuZero, EfficientZero, Gumbel, Sampled and Stochastic MuZero in
  one framework; NeurIPS 2023) fits the PyTorch/ROCm stack. MCTX (DeepMind; JAX; AlphaZero, MuZero and Gumbel
  policies, batched on the accelerator) needs JAX on ROCm: check that it runs on this GPU before choosing it.
  TD-MPC2's official code is PyTorch; DreamerV3's official code is JAX. [verified Oct 2026: projects exist as
  described; ROCm compatibility not checked]
- **One runner slot (PCB_MAX_GPU_JOBS=1):** surrogate and value-net training compete with suite runs;
  schedule them between suite runs and record GPU hours in run cards.
- **Healthy skepticism about RL claims in EDA:** an independent re-assessment of Google's RL macro placer
  built a stronger simulated-annealing baseline, evaluated the latest release against several alternative
  placers, and lists claims still unconfirmed (scalability, pre-training) (Cheng, Kahng et al., updated
  2026). Strong, tuned classical baselines at equal compute are the bar.

## 7. References

- D. Ha, J. Schmidhuber, "World Models," 2018. https://arxiv.org/abs/1803.10122
- D. Hafner et al., "Mastering diverse control tasks through world models" (DreamerV3), Nature 640, 2025.
  https://arxiv.org/abs/2301.04104 · https://danijar.com/project/dreamerv3/
- J. Schrittwieser et al., "Mastering Atari, Go, chess and shogi by planning with a learned model" (MuZero),
  Nature 2020. https://arxiv.org/abs/1911.08265
- I. Danihelka et al., "Policy improvement by planning with Gumbel," ICLR 2022.
- S. Wang et al., "EfficientZero V2: Mastering discrete and continuous control with limited data," ICML 2024.
  https://arxiv.org/abs/2403.00564
- C. Grimm et al., "The value equivalence principle for model-based reinforcement learning," NeurIPS 2020.
  https://arxiv.org/abs/2011.03506
- N. Hansen, H. Su, X. Wang, "TD-MPC2: Scalable, robust world models for continuous control," ICLR 2024.
  https://arxiv.org/abs/2310.16828
- M. Janner et al., "When to trust your model: model-based policy optimization," NeurIPS 2019.
  https://arxiv.org/abs/1906.08253
- K. Chua et al., "Deep reinforcement learning in a handful of trials using probabilistic dynamics models"
  (PETS), NeurIPS 2018. https://arxiv.org/abs/1805.12114
- D. Silver et al., AlphaZero, Science 2018. https://arxiv.org/abs/1712.01815 · D. Silver et al., AlphaGo, Nature 2016.
- A. Fawzi et al., AlphaTensor, Nature 2022 · D. J. Mankowitz et al., AlphaDev, Nature 2023.
- T. Anthony, Z. Tian, D. Barber, "Thinking fast and slow with deep learning and tree search" (Expert
  Iteration), NeurIPS 2017. https://arxiv.org/abs/1705.08439
- Y. Niu et al., "LightZero: A unified benchmark for Monte Carlo tree search in general sequential decision
  scenarios," NeurIPS 2023. https://arxiv.org/abs/2310.08348
- DeepMind, MCTX: Monte Carlo tree search in JAX. https://github.com/google-deepmind/mctx
- Z. Xie et al., "RouteNet: Routability prediction for mixed-size designs using convolutional neural network,"
  ICCAD 2018.
- H. Liao et al., "A deep reinforcement learning approach for global routing," 2019.
  https://arxiv.org/abs/1906.08809 · "Attention routing: track-assignment detailed routing using
  attention-based reinforcement learning," 2020. https://arxiv.org/abs/2004.09473
- PCBWorld: "A benchmark environment for engine-grounded PCB design automation," 2026.
  https://arxiv.org/abs/2607.05915
- C.-K. Cheng, A. B. Kahng et al., "An updated assessment of reinforcement learning for macro placement,"
  arXiv 2302.11014 (first version 2023, updated 2026). https://arxiv.org/abs/2302.11014
