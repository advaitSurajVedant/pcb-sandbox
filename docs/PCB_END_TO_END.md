# End to end: a schematic in, a placed and routed board out

Written 2026-10-08 for kit 7.1, when the human set the end goal (program.md, "Goal contract"). This note is the
plan behind program.md's "Method direction" and "Plateau and pivot rules"; where the two differ, program.md wins.
Read it with docs/PCB_ROUTING_REFERENCE.md §7.9 (placement determines routability) and §6.4 (learned components
inside classical search), and docs/PCB_WORLD_MODELS.md §3 (search with an exact engine and a learned value).

## 1. The goal and the input contract

The system takes what a designer has once the schematic is done and returns a manufacturable board. The input is
the one Quilter asks for (docs.quilter.ai, "Prepare your input board file"):
- the schematic, with a footprint assigned to every symbol;
- a starter board (.kicad_pcb) made from it: a closed board outline on Edge.Cuts, the stackup, the design rules
  (board setup and any custom rules), and the netlist, with every footprint and its pads and nets;
- the parts the human fixes, placed and locked where they must be: connectors, mounting holes, and anything
  sensitive (an antenna, a part placed for mechanical reasons). Keep-outs, copper zones and any pre-routed tracks
  in the input are fixed too;
- every other footprint outside the outline (for example dropped next to the board after "Update PCB from
  Schematic"), at any rotation.

The output is the same board with every free footprint placed inside the outline (position and rotation; the side
stays as given until a suite says otherwise) and every connection routed with legal copper. Nothing else changes:
no footprint, pad, net, rule, zone, keep-out, fixed part or outline edit. Quilter's advice holds here too: the
fewer parts are fixed, the more room the placer has.

What the system does not do yet: choose footprints, change the netlist (pin or gate swaps), resize the board,
move parts to the other side, or tune high-speed constraints beyond T4.

## 2. One loop, three kinds of moves

Placement decides most of what a router can finish (reference §7.9), so placing and routing are one search, not two
programs run in sequence:

```
 starter board ─► placer (global placement, legalization, annealing) ─► placed board
                                                                           │
   ┌────────────────────────── joint search ───────────────────────────────┤
   │ state:  the board: placement plus the routing so far                  ▼
   │ moves:  place   move, swap or rotate a part or a cluster (re-legalized)
   │         rip-up  remove the routing in a region or of a set of nets
   │         route   run the inner router on what is open
   │ value:  the predictor (how routable is this placement?) ranks and prunes moves
   │ check:  P0 and KiCad DRC (T0..T3) on every state that is kept
   └───────────────────────────────────────────────────────────────────────┘
                                         ▼
                    the best legal board in tier order, within the time budget
```

- The inner router is one pinned version of fr-keepout, frozen once it has its last fixes (program.md, line 1). The
  search calls it as a black box with a time cap; changes to it now come only through the reopen rule.
- Moves are typed macro-moves, not single tracks: a search over thousands of tiny actions per board is what makes
  routing-by-RL expensive and fragile (docs/PCB_WORLD_MODELS.md §2). With a few hundred macro-moves per board, a
  Monte Carlo tree search (AlphaZero-style: a prior over moves, a value for states, visit counts) is affordable on
  this PC, and the engine stays exact.
- What the search learns is which move to try next (prior) and how good a state is (value), never the geometry.
  Until those exist, heuristics stand in: the prior ranks parts by the unrouted and failed connections touching
  them, and the value is the routed result itself on small boards and a fast proxy (half-perimeter wirelength and
  a congestion estimate such as RUDY) on large ones. So the joint search starts before a placer exists, with rip-up
  and route moves on placed boards; place moves come with the placer, and the predictor once it qualifies.
- Rip-up and reroute is the same search with place moves switched off: choose a region or net set from the DRC
  and unrouted report, remove its copper, reroute (learned large-neighborhood search, Sonnerat et al.). Net-order
  search folds in as a parameter of the route move.
- Budget: 600 s per board in all. A placer followed by the router gets 300 s each; a search that interleaves them
  splits the 600 s as it likes.

## 3. Scoring

| Tier | Measures | Rule |
|---|---|---|
| P0 placement | the placed board equals the input except the free parts' positions and rotations (outline, stackup, rules, zones, keep-outs, tracks, fixed parts, and every footprint's pads, nets and side unchanged); every free part's courtyard inside the board area (the outline minus internal cutouts) and outside keep-out areas that forbid footprints; no courtyard overlap that involves a free part | must pass, else the result is void: T2 = 0 and a T0 failure |
| T0 integrity | as in §1.1 of the architecture doc, against the placed board (P0 has already compared it with the input) | must pass |
| T1, T2, T3 | shorts; legal completion; DRC errors, on the routed board | as now |
| T4, T5 | constraints; routed length in mm (absolute, not the ratio to half-perimeter wirelength, which changes with placement), vias, runtime | as now |

- Headline: the clean-pass rate (P0 passed, T2 = 1, T3 = 0) on the frozen placement suite, at the budget of §2.
  Mean T2 and the human-placement baseline are reported next to it.
- The Referee owns the scorer: eval/placement.py for P0 (a parsed comparison with the input, as eval's integrity
  check does, with only free parts' positions and rotations exempt; its own check of each free courtyard against
  the board area and the keep-out areas; KiCad DRC's courtyards_overlap, counting only pairs with a free part; a
  part without a courtyard counts by its pads' bounding box), then the pinned inner router and the usual T0..T5 on
  the routed board.
- P0 canaries: a part left outside, a part over an internal cutout, a part in a footprint keep-out, two overlapping
  free parts, a moved fixed part, a changed footprint, a renamed net, a part flipped to the other side, a loosened
  clearance rule, a deleted keep-out.
- A board that fails P0 scores T2 = 0 and counts as a T0 failure, on the placement suite and on the hidden test.
- Suites whose boards come placed (dev-v1, dev-v2, smoke) stay as the inner router's tests.

## 4. The placement suite, place-v1

Built by the builder from ~/pcb-data/pcbench (the dev pool; the hidden test's boards are never touched):
1. Candidates: boards with 20 to 300 footprints and 2 or 4 copper layers, whose unrouted input has no copper DRC
   errors of its own (reuse an existing screening of the pool if there is one; there was, from task pcb-c6x, when
   this was written). Prefer authors not already in a dev suite; keep each author's boards together.
2. Convert a copy of unrouted.kicad_pcb to the current format (KiCad 9: load and save it with pcbnew in Python;
   kicad-cli 9 has no pcb upgrade) and save it as reference.kicad_pcb: the human placement, unrouted.
3. Fixed parts (written to fixed.json, with the reason for each): footprints locked in the original; connectors
   (reference J, P, CN, CON or X, or a footprint whose library or name says Connector, Conn_, USB, PinHeader,
   PinSocket, TerminalBlock, Jack, Header); mounting holes and fiducials (H, MH, FID, or MountingHole or Fiducial in
   the footprint name); footprints with no pads (logos, graphics). Everything else is free.
4. input.kicad_pcb: the reference with every free footprint moved outside the outline, in rows below the board in
   reference-designator order, spaced by courtyard, at rotation 0 (the human's rotations would be a hint a real
   input doesn't have), side unchanged. The conversion code lives in router/place/make_input.py; the Referee
   freezes a copy in eval/ with the suite's release and converts the hidden test's boards with it.
5. Keep a board only if the reference passes P0 against the input (the human placement is legal by these rules)
   and the inner router routes reference.kicad_pcb to T2 = 1 within 300 s: a failure on place-v1 is then the
   placement's fault, not the router's. The inner router is fr-keepout's frozen version, so the suite is released
   after the freeze; screening before then uses fr-keepout's best scored version, and the Referee repeats the
   routing check with the frozen one before the release if they differ.
6. About 40 boards. Files: data/boards/placement/BOARD/{input.kicad_pcb, reference.kicad_pcb, fixed.json}
   (data/boards/ is git-ignored: the boards' licenses vary) and data/manifests/place-v1.json with their SHA256SUMS;
   then a referee task to freeze it as a suite through the evaluator-release request (the release still needs the
   human).

Baselines (Referee): human, the reference placement routed by the inner router (the bar), and grid packing, the
free parts in rows inside the outline in reference order, ignoring connectivity (the floor). For the hidden test,
the Referee's eval script applies the same filters to the holdout boards and scores about 40 of them, in a fixed
seeded order; it may run boards in parallel on separate pinned cores, since a run is long.

## 5. Methods, in order

1. **placement: a classical placer** (router/place/). Global placement by wirelength-plus-density optimization
   (analytical, as in DREAMPlace and Cypress; a force-directed start is fine), with fixed parts as anchors;
   legalization (remove courtyard overlaps, stay inside the outline, 90° rotations chosen by pin alignment);
   then simulated annealing on a routability-aware cost (half-perimeter wirelength, a RUDY congestion estimate,
   crossing count) for the rest of the 300 s. Gate 1: legal output end to end. Gate 2 (its milestone): P0 passes
   on every place-v1 board. Gate 3: beats the champion (grid packing until a placer wins) by the Gain rules,
   then the hidden test. Strong classical placers are the baseline that learned placers have to beat; macro
   placement showed how easily an untuned baseline makes learning look good (Cheng et al.).
2. **joint-search** (router/place/ and router/learn/). The loop of §2: tree search over typed moves, with heuristics
   and the routed result as value until the predictor qualifies, then the predictor; learned large-neighborhood
   search for the rip-up region (Sonnerat et al.); RL inside tree search for placement moves (EfficientPlace). It
   starts with rip-up and route moves on placed boards and adds place moves once the placer is past gate 1.
   Learned PCB placement has some evidence: policies trained with RL beat simulated annealing on post-routing
   wirelength on unseen circuits (Vassallo and Bajada); none of it is verified at the scale of real multi-layer
   boards.
3. **predictor: a routability predictor** (router/learn/). A fully convolutional network in the RouteNet style: from
   rasters of a placed board (pad and obstacle maps per layer, pin density, RUDY, net bounding boxes) to the routed
   result (T2 and clean pass) and DRC hotspots. Labels come from routing many placements (placer variants, perturbed
   human placements) of dev-pool boards with the inner router; the placement suite's authors stay out of training.
   It is judged by its mean per-board Kendall tau-b on an evaluation set the Referee freezes (program.md has the
   exact rule) and may prune moves only once that is 0.6 or more: macro placement's proxy correlated with routed
   wirelength at only 0.402, and optimizing it misled the search (Cheng et al.).
4. **own-router**, only if the inner router is the bottleneck: place-v1 boards whose placement the predictor or the
   human baseline says is routable, yet fail for routing reasons.

## 6. The GPU on this machine

- run.sh adds PyTorch's ROCm build to the project (approved; program.md): torch in pyproject.toml, from the ROCm
  index block in that file (download.pytorch.org, rocm7.2 as of October 2026), installed outside the agents'
  sandbox. The wheels carry the ROCm user-space libraries; the system needs only the amdgpu kernel driver and the
  user in the render and video groups (run.sh set that up). Other new packages still need a request.
- GPU jobs run through tools/gpu-run (outside the Bash sandbox, where /dev/kfd is visible), as committed code:
  `tools/gpu-run NAME uv run python router/learn/SCRIPT.py ...`, polled with `tools/gpu-run --status ID` in a later
  turn. It runs one job at a time (PCB_MAX_GPU_JOBS), the Referee's long scoring runs included: if it answers that
  a job is running, try again in a later step.
- The Ryzen CPU has a small integrated GPU; if ROCm lists two devices, use the discrete card (HIP_VISIBLE_DEVICES).
  A consumer card whose gfx target the wheels don't list needs HSA_OVERRIDE_GFX_VERSION set before torch loads
  (10.3.0 for RDNA2 cards such as gfx1031 and gfx1032; 11.0.0 for RDNA3 cards such as gfx1101 and gfx1102); set it
  in the script with os.environ.setdefault, and record it in the run card.
- The first job is the GPU check (router/learn/gpu_check.py): torch and HIP versions, the devices with their gfx
  names and memory, a timed fp32 and fp16 matrix multiply and a small convolution, written to
  registry/runs/gpu-check.json.

## 7. References

- Quilter, "Prepare your input board file": https://docs.quilter.ai/using-quilter/prepare-your-input-board-file
- N. Zhang et al., "Cypress: VLSI-Inspired PCB Placement with GPU Acceleration," ISPD 2025 (best paper), with an
  open benchmark suite: https://www.csl.cornell.edu/~zhiruz/pdfs/cypress-ispd2025.pdf, https://github.com/NVlabs/Cypress
- Y. Lin et al., "DREAMPlace: Deep learning toolkit-enabled GPU acceleration for modern VLSI placement," DAC 2019.
- C.-K. Cheng, A. B. Kahng et al., "An updated assessment of reinforcement learning for macro placement," v3 2026
  (first version ISPD 2023); the Kendall tau of 0.402 is from its Table IX: https://arxiv.org/abs/2302.11014v3
- Z. Geng et al., "Reinforcement learning within tree search for fast macro placement" (EfficientPlace), ICML 2024:
  https://proceedings.mlr.press/v235/geng24b.html
- N. Sonnerat et al., "Learning a large neighborhood search algorithm for mixed integer programs," 2021:
  https://arxiv.org/abs/2107.10201
- L. Vassallo, J. Bajada, "Learning circuit placement techniques through reinforcement learning with adaptive
  rewards," DATE 2024: https://www.um.edu.mt/library/oar/handle/123456789/131782
- Z. Xie et al., "RouteNet: Routability prediction for mixed-size designs using convolutional neural network,"
  ICCAD 2018 (docs/PCB_ROUTING_REFERENCE.md §6.4).
- T. Lu et al., "OmniLayout: A schematic-coupled multimodal benchmark for constraint-aware geometric reasoning in
  PCB layout," 2026: https://arxiv.org/abs/2607.03261 (1,681 schematic-coupled layouts; a possible later data
  source, which would need the human's approval).
