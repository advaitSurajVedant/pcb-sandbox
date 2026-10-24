# D006: data first, then method: the design for the next learning bet (lead, 2026-10-24 12:30)

## The data (what we have, and the gap the last tries had)
- runs/fixtures/<board>/raw.kicad_pcb: the designers' own routed boards for all 948 dev-pool boards, on disk since 10-11
  (fetched with ~/pcb-data/fetch-more.sh, approved 10-15). Tracks or vias in 947; 878 have 50 or more, 496 have 300 or
  more. Format: KiCad 5 or older; convert a copy with tools/kicad-cli pcb upgrade --force.
- The last learning tries used 10 (E063) to 19 (E062) of them and lost "for lack of labelled boards". So the owner is
  right: data was the gap, and the data was already here.
- Keep out of training: every board of the dev-v2 (56) and place-v2 (35) suites AND every other board by the same
  authors (metadata.normalized.json: source repository owner), so the checks stay honest. Hidden test: never.
- Our own copper (Router v40, 56 x 3 runs) stays for checks only (it is dev-v2).

## What similar systems do (from the published papers; web search is not allowed to the lead this step)
- AlphaChip (Google, chip block placement): reinforcement learning on a coarse grid, a graph network reads the netlist,
  reward = a cheap proxy (wirelength + congestion + density) instead of the full tool, pre-trained on many designs then
  tuned per chip. Lesson: cheap proxy score on a coarse grid; pre-train across many designs.
- DeepPCB (InstaDeep, PCB routing): reinforcement learning in a grid routing environment; reward per completed
  connection, penalties for vias, length and rule errors. Lesson: completion first in the reward, as our goal says.
- Learned global routing for chips (RouteNet-style congestion maps; HubRouter 2023, NeuralSteiner 2024): per-net
  images (the net's pins + the board's obstacles and crowding) go into a U-Net that marks the tiles the route should use;
  a classic router then lays the real path inside them. Every net of every routed design is a training sample, so
  labels are plentiful. Neural A* learns the cost map so a plain A* finds expert-like paths.
- Our pick: the HubRouter/NeuralSteiner pattern first (supervised, cheap, plentiful labels, a classic algorithm keeps
  the copper legal), feeding the traffic planner we already have (E074). Reinforcement learning only after that shows a
  gain, with the planner as its environment.

## Format: how to feed it in
- Grid: the E074 planner's coarse tiles (router/plan/), sized in units of the board's track pitch (width + clearance),
  so boards with different rules look alike. Sections, not whole boards: a crop around the net's span plus a margin,
  fixed size (e.g. 64 x 64 tiles), padded; fully convolutional, so whole boards work at use time.
- Input channels per layer: other nets' pads, this net's pads, through-hole pads and via-able tiles, keepouts and
  outline, distance to the edge, pin density, crowding estimate (sum of all nets' bounding boxes over area).
- Remove: silkscreen, text, graphics; pours (nets the designer filled, mostly ground) leave the labels but their pads stay
  as obstacles. Add: 8 rotations/mirrors and the front/back swap as augmentation.
- Label: the tiles (per layer) the designer's copper of that net passes, and its via tiles.

## Training method
- U-Net, loss = weighted cross-entropy + dice (route tiles are rare), on the GPU through tools/gpu-run.
- Split by author: 80% train, 10% for choosing epochs, 10% held out; the eval-suite authors are out of all three.

## Score and environment
- Model check (held-out authors): share of the designer's route tiles inside the predicted corridor at the same
  corridor area as the baseline (the planner's own shortest path widened to the same area). Bar: +10 points over the
  baseline (E063 was 0.692 vs 0.699; its bar 0.795).
- Choice that matters: the planner's per-net cost = its current cost minus a weight x log(probability). Planner check on
  the 17 hard dev-v2 boards: overfull edges and connections given room, with vs without.
- Router check (the Referee): lay + Freerouting (settings unchanged) on the 17 boards, connections closed and clean
  boards vs E074 without the prior and vs Router v40.
