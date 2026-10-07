# PCB Routing — Research Reference for an Autonomous Sandbox

Compiled October 2026. Scope: automatic routing of printed circuit boards, from tiny single-layer toy boards to dense multilayer high-speed boards, and the classical and learned methods used to build and improve routers.

Tool and version facts change quickly. Tags used below:
- **[verified Oct 2026]** checked against the linked sources when this was compiled
- **[computed]** numbers produced from the stated formulas
- **[rule of thumb]** engineering heuristic, not a law
- **[open question]** not settled by anyone yet

---

## 0. How to read this file

- This is a reference library, not a task list. Nothing here is an instruction. It describes what is known, what has been tried, and where the hard parts are, so experiments can be designed from an informed position.
- Sections are self-contained; read what the current question needs. §1–§5 cover the problem, tooling, classical algorithms, data and evaluation. §6 covers learning methods by training stage. §7 is the PCB engineering knowledge needed for multilayer and high-speed boards. §8–§9 summarize the research landscape and one rough progression. §11 lists sources.
- Units are millimetres unless noted. 1 mil = 0.0254 mm. 1 oz/ft² copper ≈ 35 µm ≈ 1.378 mil. KiCad's Y axis points down; Specctra's points up.
- Code snippets are illustrations of techniques (they were run and work as written), not prescribed implementations.

Local context (fill in):
```
Machines / GPU:            ...
KiCad version:             ...
Target boards:             ...
Fab / rule set:            ...
Time budget per experiment: ...
```

## Contents
1. The problem
2. Formats, tooling and representations
3. Classical routing algorithms (the baselines to beat)
4. Data: boards for training and testing
5. Evaluation, objectives and reward hacking
6. Learning methods by training stage
7. Multilayer, high-speed and manufacturing knowledge
8. Research landscape (what has been tried and what it showed)
9. A rough progression (one plausible path, not a plan)
10. Glossary
11. References

---

## 1. The problem

### 1.1 What "full routing" means

Inputs:
- Board outline (Edge.Cuts), keepouts and rule areas.
- Stackup: copper layers, dielectric thicknesses, εr, copper weights.
- Placed footprints with pads (shape, size, layer set, drill for through-hole), some possibly locked.
- Netlist: which pads belong to which net. Net classes: track width, clearance, via size/drill, diff-pair width/gap.
- Zones (copper pours/planes), their nets, fill and thermal-relief settings.
- Custom rules: layer- or class-dependent clearances, length/skew limits, and so on.

Outputs: tracks (straight segments, optionally arcs) and vias such that:
1. Every net is fully connected (zero unconnected items; zones may supply part of the connectivity).
2. There are zero design-rule violations (DRVs): clearance, track width, via annular ring/drill, hole-to-hole, edge clearance, shorts.
3. Electrical constraints hold: impedance-correct widths per layer, diff pairs coupled and matched, length/skew groups within tolerance, adequate width on power nets.
4. Quality is good: short total length, few vias, manufacturable geometry, sensible layer usage.

A compact formalization used by PCBWorld (2026): choose a routing state `s` to

```
minimize   λw·ℓ(s) + λv·n_via(s)
subject to n_drv(s) = 0
```

where ℓ is total wirelength and n_drv counts DRC violations, including unconnected items. Real boards add constraint terms (skew, coupling, impedance) on top.

### 1.2 Sub-problems in a routing flow

| Stage | What it decides | Typical techniques |
|---|---|---|
| Constraint setup | net classes, widths per layer, clearances, diff pairs, length groups | interface specs + stackup calculation |
| Fanout / escape | how each dense pad (BGA, QFN) leaves its component: stub, via location, layer | patterns (dog-bone, via-in-pad), network flow, RL (FanoutNet) |
| Global routing | which region/channel and layer each net uses; congestion budget | coarse grid (GCells) + maze/Steiner + negotiation |
| Layer assignment / via planning | which segments go on which layer, where vias go | ILP/DP, heuristics |
| Detailed routing | exact geometry obeying clearance | maze/A* on a fine grid, gridless shape-based search, push-and-shove |
| Conflict resolution | what happens when nets block each other | rip-up and reroute, negotiated congestion (PathFinder) |
| Post-route optimization | cleanup | pull-tight, 45° smoothing, via removal, segment merging, teardrops |
| Constraint tuning | timing and coupling | meanders for length matching, diff-pair skew compensation |
| Planes and pours | power/ground distribution | zone fill, thermal reliefs, stitching vias |
| Verification | legality and electrical sanity | DRC (ground truth), connectivity, optional SI/PI checks |

Small boards collapse most of this into "detailed routing + rip-up". Dense multilayer boards need all of it, and the early stages (fanout, global routing, layer assignment) decide whether detailed routing can succeed at all.

### 1.3 Complexity facts

- One 2-pin connection on a grid with fixed obstacles is easy: BFS/Dijkstra/A*, polynomial time.
- One multi-pin net is a Steiner tree problem. The rectilinear Steiner minimal tree (RSMT) is NP-hard (Garey & Johnson 1977), but good heuristics exist; FLUTE is optimal up to 9 pins. In the rectilinear metric a minimum spanning tree over the pins is at most 1.5× the RSMT length (Hwang 1976).
- Routing many nets without conflicts is NP-hard in general; even restricted channel-routing variants are NP-complete (Szymanski 1985, dogleg channel routing).
- Sequential net-by-net routing is order dependent: an early net can wall off later ones. Nearly every practical router therefore iterates (rip-up and reroute, negotiation) or searches over orders.
- State size grows quickly with resolution [computed]:

| Board | Grid pitch | Cells per layer |
|---|---|---|
| 50 × 50 mm | 0.1 mm | 0.25 M |
| 100 × 100 mm | 0.1 mm | 1 M |
| 100 × 100 mm | 0.05 mm | 4 M |
| 200 × 200 mm | 0.025 mm | 64 M |

Multiply by the layer count. A policy that moves one cell per action faces episodes of thousands to millions of steps, which is the core reason cell-by-cell RL breaks down on real boards (§2.5, §8).

### 1.4 Difficulty ladder (small → complex)

One way to organize boards by the new difficulty each level introduces. PCBWorld-Bench (2026) provides concrete datasets for several rungs.

| Level | Board type | New difficulty | Typical failure | Reference data / tools |
|---|---|---|---|---|
| L0 | 1 layer, coarse grid, 2-pin nets, 5–10 nets | path finding + mutual blocking | early nets wall off later ones | Jumanji Connector; PCBWorld D1 (1 layer, 5 nets, 10 pads, grids 10–500) |
| L1 | 1 layer, multi-pin nets, obstacles | Steiner trees, tree-to-pin connections | long detours, unreachable pins | synthetic generators |
| L2 | 2 layers + vias, real rules (gridless or fine grid) | via cost, via clearance, layer preference | via spam, clearance errors at vias | PCBWorld D2 (2 layers, 4–6 nets, 8–21 pads) |
| L3 | real small boards, 2–4 layers, 10–50 nets, mixed SMD/THT, wide power nets | net classes, pours, real footprint geometry | DRC failures at pads; power nets too thin | PCBWorld D3-A (2–13 nets, 6–31 pads), D3-B (5–42 nets, 31–100 pads), 2–4 layers |
| L4 | 4 layers with GND/PWR planes | plane connections replace routing for power; via budget; reference planes | planes cut into islands; too many vias | stripped open-source 4-layer boards |
| L5 | constrained signals: diff pairs, length groups, impedance widths per layer | coupled routing, meanders, layer-dependent widths | uncoupled pairs, skew out of tolerance | boards with USB, Ethernet, HDMI, DDR |
| L6 | fine pitch: 0.5 mm QFN/QFP, BGA 0.8 mm (dog-bone) and ≤0.65 mm (via-in-pad/HDI) | escape planning; layer count driven by escape | trapped inner balls | boards with FPGAs/MCUs in BGA |
| L7 | 6–10+ layers, hundreds to thousands of nets, high-speed buses | global planning, layer assignment by reference plane, return paths, crosstalk | congestion collapse, SI violations | PCBWorld D3-C (6–451 nets, 101–2,103 pads, 2–8 layers); OrthoRoute's backplanes |

How steep the ladder is in practice [verified Oct 2026, PCBWorld Table 3; clean pass = fully connected and DRV-free], on D2 / D3-A / D3-B:
- Freerouting: 1.00 / 0.80 / 0.78
- KiCadRoutingTools: 1.00 / 0.74 / 0.20
- PPO policy trained only on D2: 1.00 / 0.86 / 0.45
- GPT-5.4 acting through the engine: 0.96 / 0.65 / 0.00

None of the evaluated methods reliably solves the large real boards.

---

## 2. Formats, tooling and representations

### 2.1 Board data formats

**KiCad `.kicad_pcb`** is S-expression text, coordinates in mm, Y down. Items relevant to routing look like this (KiCad 10 style):

```
(footprint "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm" (at 100 50 90) ...
  (pad "1" smd roundrect (at -2.475 -1.905) (size 1.95 0.6)
       (layers "F.Cu" "F.Paste" "F.Mask") (net "SDA") ...))
(segment (start 101.2 48.0) (end 105.0 48.0) (width 0.25) (layer "F.Cu") (net "SDA") ...)
(arc (start ...) (mid ...) (end ...) (width 0.25) (layer "F.Cu") (net "SDA") ...)
(via (at 105.0 48.0) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net "SDA") ...)
(zone (net "GND") (layer "B.Cu") ... (polygon (pts ...)) ...)
```

Net references changed between versions [verified Oct 2026]: KiCad 9 and earlier write a numbered net table, `(net 3 "SDA")` on pads and `(net 3)` on segments and vias. KiCad 10 (file format 20251028) writes net names instead and drops the numbered table; its reader still accepts the old numeric form, so a parser has to handle both. Other syntax (UUIDs, new tokens) also changes between major versions. The KiCad file-format documentation (dev-docs.kicad.org, File Formats) can lag behind; KiCad's own reader/writer source (`pcb_io_kicad_sexpr`) is the final authority.

Net classes and most rule settings live in the project file (`.kicad_pro`, JSON). Custom rules live in `.kicad_dru`, which must start with `(version 1)`; an illustrative fragment:

```
(version 1)
(rule "USB pair"
  (condition "A.hasNetclass('USB')")
  (constraint track_width (opt 0.25mm))
  (constraint diff_pair_gap (opt 0.15mm)))
(rule "HV spacing on outer layers"
  (layer outer)
  (condition "A.hasNetclass('HV') && !B.hasNetclass('HV')")
  (constraint clearance (min 1.0mm)))
```

Since KiCad 9 a net can belong to several net classes; the 9/10 docs use `hasNetclass()`, while the older `A.NetClass == 'USB'` form is still accepted but compares against the combined class name in early 9.0.x releases.

**Specctra DSN / SES** is the classic autorouter interchange (heritage of the Specctra / Allegro PCB Router). A `.dsn` describes structure (boundary, layers, rules/clearances), placement, library (images and padstacks), network (nets, classes) and any existing wiring; the router returns a `.ses` session with routed wires and vias. Coordinates use a declared resolution unit and a Y-up convention. Freerouting reads DSN and writes SES.

DSN/SES with KiCad [verified Oct 2026]:
- The SWIG `pcbnew` module exposes `ExportSpecctraDSN(...)` and `ImportSpecctraSES(...)` (check signatures with `help()` in your version).
- Third-party tool authors report that `pcbnew.ImportSpecctraSES` needs a GUI display, that KiCad 10's `kicad-cli` has no Specctra subcommands, and that the IPC API client (`kipy`) has no Specctra support. One reported workaround is a pure-Python SES → `.kicad_pcb` applier: parse wires/vias from the SES, scale by the SES resolution, flip Y, map SES net names to board nets, and splice `(segment …)` / `(via …)` nodes into the board file while leaving everything else byte-identical.

**Other formats**: IPC-2581 and ODB++ are manufacturing hand-off formats (final copper, not routing tasks). KiCad imports Altium, EAGLE and EasyEDA designs among others, which widens the pool of usable boards (check import fidelity with DRC).

### 2.2 Programmatic access to KiCad [verified Oct 2026]

- **Versions**: KiCad 10.0.0 was released 2026-03-20; bug-fix releases followed (10.0.5 on 2026-07-22).
- **SWIG `pcbnew` bindings**: deprecated since 9.0, still shipped in 9 and 10, slated for removal in KiCad 11. They are a raw binding over internal C++ classes, so they change between major versions. They run headless in a plain Python process (load a board, edit items, save), which makes them convenient for batch pipelines today but a dead end long term.
- **IPC API**: Protobuf messages over NNG sockets to a *running* KiCad instance; the official Python client is `kicad-python` (import name `kipy`; requires KiCad 9 or later). In KiCad 9/10 it requires the GUI (an editor open, API server enabled in Preferences) and does not cover plotting/export, which stay with `kicad-cli`. It reads and creates tracks, vias, nets, footprints and stackup data, with commits that integrate with undo.
- **`kicad-cli`**: headless DRC is the most useful command for evaluation:

  ```
  kicad-cli pcb drc --format json --severity-all --exit-code-violations \
                    --units mm -o drc.json board.kicad_pcb
  ```

  Other options: `--schematic-parity`, `--refill-zones`, `--save-board`, `--all-track-errors`, `--severity-error | --severity-warning | --severity-exclusions`, `--define-var KEY=VALUE`. The JSON report lists violations (type, severity, positions, item references) and unconnected items; inspect a real output to confirm field names for your version.
- **PCBWorld** (LG AI Research, July 2026) exposes the KiCad engine as headless Python APIs built against KiCad 9.0.8 and kicad-python 0.6.0: 58 APIs, of which 14 reproduce the core interactive-router (PNS::ROUTER) operations, 28 wrap DRC and board-state extraction, and 16 are utilities. Each environment instance owns its own engine, so it runs vectorized. Code: https://github.com/LGAI-Research/PCBWorld. Worth reading even if unused, since it solves headless engine access and DRC in the loop.
- **Pure-file approach**: parse and write `.kicad_pcb` S-expressions directly (generic `sexpdata`, or KiCad-specific parsers such as `kiutils`; confirm support for the target KiCad version) and use `kicad-cli` only for DRC. This decouples the environment from API churn, at the cost of re-implementing geometry checks for the inner loop.

### 2.3 Geometric models of the routing space

**Uniform grid** (3-D lattice: layer × y × x).
- Pitch is often set to track width + clearance so that tracks in adjacent cells are legal by construction. Finer pitch reduces quantization waste but multiplies state (table in §1.3).
- Pads rarely sit on-grid, so routers add pin access points: short legal stubs from the pad to the nearest usable cells.
- Moves are 4-connected (Manhattan) or 8-connected (octilinear; diagonal step cost √2; needs corner-cutting checks). A layer change is a via edge with a via cost. A through via occupies every layer at that location; blind/buried vias only the layers they span.

**Configuration space (obstacle inflation).** Inflate each obstacle by (moving track's half-width + clearance) and treat the moving track as its centerline: any centerline path that avoids the inflated obstacles satisfies clearance. With several net classes the inflation depends on the pair of classes, so per-class obstacle maps are needed.

**Gridless / shape-based.** Free space is represented as polygons or tiles: corner stitching (Ousterhout 1984), visibility graphs, trapezoidal or rectangular decompositions. Freerouting's autorouter (Java, open source) runs a maze search over free-space regions ("expansion rooms" joined by "doors", where a door is a shared edge between two rooms) rather than over a fixed grid, followed by a separate optimization phase. In current sources these live under `autoroute/expansion/` and `autoroute/maze/` (`MazeSearchEngine`; older releases called it `MazeSearchAlgo`). KiCad's interactive router (PNS) is gridless: walkaround, shove, line optimizer, diff-pair and meander placers (C++ source under `pcbnew/router/`).

**Track graphs.** VLSI style: each layer has a preferred direction with tracks at fixed pitch; vias connect crossing tracks. The classic 2-layer PCB strategy (horizontal on one layer, vertical on the other) is the same idea. OrthoRoute uses a Manhattan lattice for dense backplanes.

**Topological (rubber-band) representation.** Decide each route's *topology* first (which side of every obstacle it passes, its homotopy class), then compute exact geometry. SURF (Dai, Dayan, Staepelaere; DAC 1991, IEEE Design & Test 1993) introduced the rubber-band sketch for multichip-module routing. Commercial topological routers exist (TopoR; Altium's Situs autorouter is also described as topological). Advantages: no grid, any-angle routes, and a new path can always be threaded between existing ones topologically; legality of the final geometry is checked and repaired afterwards.

**Arcs and any-angle.** KiCad supports arc tracks; any-direction length matching has its own literature (arXiv 2407.19195).

### 2.4 Converting between representations

- **Grid path → KiCad copper**: merge collinear runs of cells into segments; place a via (net-class size) at each layer change; snap the first and last segment to pad centers or pad access points; set widths from the net class and layer; optionally pull-tight (§3.9); then run DRC. Grid-legal does not imply DRC-legal (pad shapes, via pads, diagonal corners, arcs).
- **KiCad copper → action sequence** (for imitation learning): per net, build a graph of segments and vias, pick a canonical traversal (for example depth-first from the lowest-numbered pad), and emit start / waypoint / via actions in that order; order nets by a fixed rule. The choice of canonical order affects what a cloned policy learns.
- **KiCad ↔ DSN/SES**: §2.1.

### 2.5 Representations for learning

| Representation | Encodes | Typical model | Strengths | Weaknesses |
|---|---|---|---|---|
| Raster tensors per layer: obstacles, own-net pins, target pins, other-net copper, keepouts, congestion/history, distance fields | geometry on a grid | CNN / U-Net, egocentric crops, multi-scale pyramids | simple, GPU-friendly, translation-equivariant | resolution vs size trade-off; exact clearances lost |
| Entity tokens: each pad/track/via/candidate point is a token (type embedding + Fourier features of coordinates) | exact geometry as a set | Transformer; pointer network over candidate points | exact coordinates; no grid blow-up; variable board size | needs good candidate generation; attention cost grows with token count |
| Graphs: pads, nets, components; netlist hypergraph; routing-resource graph | connectivity / topology | GNN (message passing, GAT) | natural for net ordering and congestion prediction | geometry must be added as features |
| Permutations / sequences: net order, pin order | ordering decisions | attention models from neural combinatorial optimization (pointer networks; Kool et al. 2019; POMO 2020) | learns orderings for a classical router directly | inherits the classical router's limits |

Action-space options:
1. **Cell moves** (up/down/left/right/via), as in Jumanji's Connector. Horizon grows with path length in cells.
2. **Segment-level actions on engine-proposed candidate points**, as in PCBWorld: `net_select`, `start_route`, `make_line(p_end, routing_mode)`, `make_via`, `finish`, `net_end`, where routing modes are the interactive router's walkaround / push-and-shove / mark-as-obstacle. Horizon grows with the number of segments, and the engine guarantees each segment is legal.
3. **High-level decisions inside a classical router**: net order, per-net cost weights, rip-up victim, fanout pattern, layer choice. Horizon grows with the number of nets.
4. **Whole-solution generation**: a generative model outputs a routing map or heatmap and a classical legalizer finishes it (§6.8).

Key empirical result [verified Oct 2026, PCBWorld §5.2]: grid-action RL baselines (A2C from Jumanji, and Sable, the reported state of the art on Connector) degraded as grids got finer; A2C collapsed by 100×100 and Sable by 200×200. PPO acting through segment-level engine actions kept near-perfect routability from 50×50 up to 500×500. The authors' explanation: with cell moves the decision horizon grows with resolution and credit assignment fails; with segment actions it does not.

### 2.6 Symmetries and augmentation

- Square-grid dihedral group D4 (4 rotations × reflection = 8 variants). Valid when rules are isotropic; with preferred layer directions a 90° rotation also swaps the layers' preferred directions.
- Top/bottom mirror when the stackup is symmetric (layer order reversed, footprints flipped).
- Net relabeling: outputs should not depend on net IDs, so permuting IDs is free augmentation.
- Translation and cropping for local (egocentric) models.
- Rule randomization (clearance, width, via sizes) against overfitting to one fab's rule set.

---

## 3. Classical routing algorithms (the baselines to beat)

### 3.1 Maze routing and its descendants

- **Lee (1961)**: breadth-first wavefront from the source, labeling each cell with its distance, then backtrace from the target. Finds a shortest path on a unit-cost grid whenever one exists; time and memory O(cells).
- **Hadlock (1977)**: orders expansion by detour number (steps taken away from the target), an early A*-like idea.
- **Soukup (1978)**: line search toward the target, falling back to BFS when blocked. Faster on open boards, not optimal.
- **Weighted search**: Dijkstra for non-uniform costs; **A\*** (Hart, Nilsson, Raphael 1968) adds an admissible heuristic: Manhattan distance × minimum cell cost, plus via_cost × |Δlayer| when the target is on another layer; octile distance `max(dx,dy) + (√2−1)·min(dx,dy)` for 8-connected moves.
- **Typical cost terms**: length; bends (the search state must then include direction); vias; wrong-way travel on a layer with a preferred direction; congestion (present + history, §3.5); proximity to other nets (soft clearance); penalties for crossing plane splits or keepouts on high-speed nets.
- **Variants**: bidirectional search; multi-source/multi-target search (expand from the whole routed tree of a net and stop at any unconnected pin); bounded windows (bounding box + margin) for speed.

```python
import heapq

def astar(cost, src, dst, via_cost=10.0):
    """cost[l][y][x]: cost to enter a cell (float('inf') = blocked).
    src, dst: (layer, y, x). Returns a list of cells or None.
    Simplification: a via only needs the two cells it joins to be free."""
    L, H, W = len(cost), len(cost[0]), len(cost[0][0])
    def h(n):  # admissible when every cell cost >= 1
        return abs(n[1]-dst[1]) + abs(n[2]-dst[2]) + via_cost*abs(n[0]-dst[0])
    g, parent = {src: 0.0}, {src: None}
    pq = [(h(src), 0.0, src)]
    while pq:
        f, gc, n = heapq.heappop(pq)
        if n == dst:
            path = []
            while n is not None:
                path.append(n); n = parent[n]
            return path[::-1]
        if gc > g[n]:
            continue                              # stale heap entry
        l, y, x = n
        for m in [(l, y+1, x), (l, y-1, x), (l, y, x+1), (l, y, x-1),
                  (l+1, y, x), (l-1, y, x)]:      # last two = via moves
            ml, my, mx = m
            if not (0 <= ml < L and 0 <= my < H and 0 <= mx < W):
                continue
            ng = gc + cost[ml][my][mx] + (via_cost if ml != l else 0.0)
            if ng < g.get(m, float('inf')):
                g[m], parent[m] = ng, n
                heapq.heappush(pq, (ng + h(m), ng, m))
    return None
```

### 3.2 Line-probe routers

Mikami–Tabuchi (1968) and Hightower (1969) extend line segments from source and target and look for intersections. They use little memory and are fast, but are incomplete (they can miss paths that exist). Mostly historical, though the idea of escape lines survives in shape-based routers.

### 3.3 Multi-pin nets

- Decompose into 2-pin connections with a minimum spanning tree (Prim or Kruskal on Manhattan distance), or route incrementally: connect the next pin to the nearest point of the already-routed tree with a multi-source search.
- Steiner points shorten trees (rectilinear MST ≤ 1.5 × RSMT). FLUTE (Chu & Wong, IEEE TCAD 2008) builds near-optimal RSMTs quickly and is optimal up to 9 pins.
- **HPWL** (half-perimeter of the pins' bounding box) equals the RSMT length for 2- and 3-pin nets. For Manhattan routing it is a lower bound on each net's routed length. With 45° or any-angle segments the bound loosens (a diagonal covers Δx and Δy at once), so treat Σ HPWL as a normalizer rather than a strict bound there.

### 3.4 Net ordering

- Common heuristics: shortest (smallest bounding box) first; most constrained first (fewest alternative paths, highest local pin density); critical first (high-speed, diff pairs, length groups); power nets last or delegated to planes and pours.
- Bounding-box overlaps and rat's-nest crossings estimate how strongly nets interact.
- Orders can be searched (random restarts, permutation GAs, learned ranking in §6.4). Negotiation-based routers (§3.5) reduce sensitivity to order.

### 3.5 Rip-up and reroute; negotiated congestion

- **Rip-up and reroute (RRR)**: route everything, then repeatedly remove nets involved in conflicts and reroute them with updated costs (Nair 1987 is the classic iterative global-wiring version).
- **PathFinder** (McMurchie & Ebeling, FPGA 1995): nets may share resources at first, and sharing gets progressively more expensive until it disappears. Node cost:

  ```
  c(n) = (b(n) + h(n)) · p(n)
    b(n)  base cost of the resource (length/delay)
    h(n)  history cost: grows every iteration the node is overused (memory of chronic hot spots)
    p(n)  present-congestion factor from current occupancy, e.g. 1 + pres_fac·max(0, occ(n)+1−cap(n))
    pres_fac is multiplied every iteration (VPR's documented defaults include an initial
    value of 0.5 and a multiplier of 1.3; check the current VTR docs)
  ```

  Each iteration rips up and reroutes every net (or only nets on overused nodes) against current costs, and it converges when no node exceeds capacity. History cost is what breaks oscillations in which two nets keep trading the same spot.

```python
from collections import Counter, defaultdict

def pathfinder(nets, route_net, base, cap, max_iters=50,
               pres_fac=0.5, pres_mult=1.3, hist_fac=1.0):
    """route_net(net, cost_fn) -> list of nodes (e.g. A* with cost_fn as cell cost)."""
    hist = defaultdict(float)
    occ, routes = Counter(), {}
    for it in range(max_iters):
        for net in nets:
            if net in routes:
                occ.subtract(routes[net])          # rip up only this net
            cost = lambda n: (base(n) + hist[n]) * (1 + pres_fac * max(0, occ[n] + 1 - cap(n)))
            routes[net] = route_net(net, cost)     # sees every other net's current usage
            occ.update(routes[net])
        over = [n for n in occ if occ[n] > cap(n)]
        if not over:
            return routes, it                      # legal: nothing shared
        for n in over:
            hist[n] += hist_fac * (occ[n] - cap(n))
        pres_fac *= pres_mult
    return routes, max_iters                       # best effort, still overused
```

- **Where it is used**: FPGA routers (VPR), VLSI global routers (NTHU-Route 2.0, the FastRoute family), detailed routers (TritonRoute, Dr.CU), and PCB: OrthoRoute is a GPU-accelerated PathFinder on a Manhattan lattice.
- **PCB specifics**: capacity per grid cell per layer is 1 (one net); occupancy means any part of a net's inflated copper covers the cell; a through via adds occupancy on all layers.
- **Failure modes**: slow convergence on very congested boards (often an unroutable placement), oscillation, and long detours that satisfy capacity but break length constraints. Common remedies: rip up only conflicting nets, cap iterations, raise the history weight, re-plan at the global level.

### 3.6 Push-and-shove and walkaround (interactive-router algorithms)

KiCad's interactive router (PNS, contributed by CERN) provides walkaround (route around obstacles on the shorter side), shove (displace other nets' tracks and vias recursively to make room while preserving clearance), mark-as-obstacle/highlight-collisions, a line optimizer that removes redundant corners, diff-pair routing, and meander/length tuning. These operations are local, geometric and legality-preserving. They make excellent primitives for an agent (PCBWorld exposes walkaround / push_n_shove / mark_as_obstacles as action modes) but do no global planning by themselves.

### 3.7 Fanout and escape routing

- **Patterns**: dog-bone fanout (short stub from the pad to a via in the gap between four balls) is standard for BGA pitch of about 0.8 mm and up. Via-in-pad (filled and plated over, VIPPO/POFV) or HDI microvias (laser-drilled, usually one layer deep) serve ≤0.65/0.5 mm pitch. QFN/QFP fanout uses short outward stubs with vias just outside the land pattern.
- **Layer count** [rule of thumb]: with one track fitting between adjacent pads/vias, the top layer escapes the two outer rows, and each additional signal layer escapes roughly one to two more rows, so required signal layers grow with the number of signal rows. Ground/power balls in the interior and fewer signal balls reduce it; fitting two tracks between pads changes the arithmetic.
- **Network-flow models**: escape routing maps to max-flow / min-cost flow on a graph of pin positions with node and edge capacities. Modeling the diagonal capacity between staggered vias correctly is subtle; work from Martin Wong's group at UIUC gave a flow model with correct diagonal capacity and an optimal algorithm for unordered escape, plus algorithms for differential-pair escape and layer assignment. *Ordered* escape (pins must leave in an order matching the receiving component, so the area routing between them stays planar) is harder; B-Escape (boundary routing, Wong group with Fujitsu Labs) and min-cost-flow formulations of simultaneous escape (Sattar & Ignjatovic 2016) address it.
- **Learning**: FanoutNet (AAAI 2023) uses PPO with CNN + attention policy and value networks to choose fanout locations and vias on multilayer PCBs, as a pre-routing stage that improves a downstream router. A 2025 SPIE paper applies DQN to escape routing on 25×26 grids with 30–90 pins (small scale).

### 3.8 Length matching and differential pairs

- **Length/delay matching** adds meanders (serpentines, trombones, sawtooth) to shorter members of a group until lengths or delays agree within a tolerance derived from the timing budget (§7.3).
- **Algorithms**: Ozdal & Wong's Lagrangian-relaxation router reserves extra routing resources around nets *during* routing so that min-max length bounds can be met (IEEE TCAD; earlier ICCAD 2003 version); two-layer bus routing for high-speed boards (ACM TODAES 2006); BSG-Route for length-constrained routing in general planar topologies; obstacle-aware any-direction length matching by dynamic programming (arXiv 2407.19195, 2024).
- **Meander geometry** [rule of thumb]: keep the gap between meander segments at roughly 3–4× trace width or more (self-coupling shortens the effective added delay), place meanders near the source of mismatch, and avoid meanders over plane splits.
- **Differential pairs**: route as one coupled object (a centerline with effective width 2w + s); keep the gap constant; minimize uncoupled length at pads and vias; compensate intra-pair skew close to where it is created (small bumps rather than one large meander at the end); keep both members on the same layers with the same number of vias; place ground return vias next to signal vias when changing layers.

### 3.9 Post-route optimization

- Pull-tight / shortcut: replace any sub-path with a straight segment when legal, repeating until nothing improves; 45° corner smoothing; collinear merging; via removal (move a segment onto one layer); delete dangling stubs and floating copper.
- Freerouting separates routing passes from a later route-optimization phase (its README reports optimization time and improvement separately).
- Teardrops (generated natively by KiCad since 7.0; per-pad/via properties since 8.0) and zone refill. Refilling pours changes clearance results, so DRC should refill zones (`--refill-zones`) when pours exist.

### 3.10 Exact methods for small instances

- **ILP (multi-commodity flow)** on a routing graph G = (V, E):

  ```
  y[k,e] ∈ {0,1}   net k uses edge e
  f[k,t,e] ≥ 0     flow from net k's root to its terminal t on edge e (Steiner-tree formulation)
  flow conservation for each (k,t);   f[k,t,e] ≤ y[k,e]
  Σ_k use(k,v) ≤ 1 for each vertex v  (vertex-disjoint nets; include inflated footprints)
  minimize Σ_k Σ_e cost(e)·y[k,e]
  ```

  Solvable to optimality (or with a proven gap) for grids of up to a few thousand vertices with tens of nets, using CP-SAT (OR-Tools), HiGHS or a commercial MIP solver. Uses: optimality gaps on small boards, perfect labels for imitation learning, sanity checks for heuristics.
- **SAT / MaxSAT** formulations (vertex-disjoint paths as Boolean constraints) also work at small sizes.
- **Planted instances** (§4.1) give a known feasible solution without solving anything.

### 3.11 Two-stage global → detailed routing

For large boards: partition into tiles (GCells), give each tile boundary per layer a capacity (tracks that fit), global-route nets on the coarse graph (Steiner + maze + negotiation) to obtain corridors and layer assignments, then detail-route inside the corridors. VLSI work here is mature: FastRoute, NTHU-Route 2.0 and BoxRouter for global routing; TritonRoute and Dr.CU for detailed routing; benchmark suites from the ISPD 2007/2008 global-routing and ISPD 2018/2019 detailed-routing contests. PCB differences: irregular obstacles (connectors, mounting holes), few layers, very different rules per net, pads on both sides, and a fanout stage that dominates density near BGAs.

### 3.12 Existing routers usable as baselines or references [verified Oct 2026]

| Router | License / form | Method (short) | Interface | Notes |
|---|---|---|---|---|
| Freerouting | GPLv3, Java, 2.x releases | shape-based maze search, multi-pass rip-up/reroute, then optimizer | DSN in, SES out. CLI: `-de in.dsn -do out.ses -dr <rules file>`; `-mp <max passes>` and `-inc <ignored net classes>` still work but print deprecation warnings from v2.5.0 in favor of `--router.autorouter.max_passes` and `--router.autorouter.ignore_net_classes`; headless with `--gui.enabled=false` (see `docs/command_line_arguments.md` in the repo); Docker image `ghcr.io/freerouting/freerouting`; beta HTTP API (`api.freerouting.app/v1`, self-hostable, Python client) | strongest open baseline in PCBWorld: clean pass 1.00 / 0.80 / 0.78 on D2 / D3-A / D3-B |
| KiCadRoutingTools | MIT, Python + Rust | grid-based A* (Rust-accelerated) | KiCad 9/10 plugin + CLI | diff pairs, pin swapping with schematic update, GND via placement, length/time matching, planes; PCBWorld: 1.00 / 0.74 / 0.20 |
| OrthoRoute | open source, Python + CUDA/CuPy | GPU PathFinder on a Manhattan lattice | KiCad IPC-API plugin; headless "cloud" mode | built for huge regular backplanes (an 8,192-net example) and BGA escape; its author says it is not general-purpose; scored poorly on general boards in PCBWorld |
| KiCad interactive router (PNS) | GPL, C++ | gridless walkaround / shove / optimizer | inside KiCad; wrapped by PCBWorld | primitives, not an autorouter |
| DeepPCB (InstaDeep) | commercial cloud | RL-based placement and routing | upload DSN / design | algorithm details unpublished beyond RL at scale (Ray on Kubernetes per their blog) |
| Quilter | commercial | "physics-driven" RL for placement + routing | upload ECAD files | by its own description currently strongest on test boards, fixtures and evaluation boards |

PCBWorld reports stochastic methods (Freerouting, RL agents) as means over 4 seeds. Comparisons are only meaningful at matched time budgets.

---

## 4. Data: boards for training and testing

### 4.1 Synthetic boards

- **Random placement + random nets**: control net count, pins per net, pin-pitch families (2.54 / 1.27 / 0.65 / 0.5 mm), obstacle density, layer count, rule set and board shape. Risk: many instances are unsolvable (wasted compute, misleading failure signal) or trivially easy.
- **Planted-solution generation**: on an empty board, draw non-overlapping routes first (random walks, or A* paths under randomized costs, optionally with vias), record their endpoints as pads, then erase the copper. Every instance is solvable by construction, and the planted routing is an upper bound on achievable length. Difficulty knobs: number of routes, tortuosity, density, number of layer changes.
- **Existing generators**: Jumanji's Connector generator (JAX, grid, pairs of points); PCBWorld's D1 (the Connector distribution exported to KiCad format at grid sizes 10–500) and D2 (gridless 2-layer boards with configurable nets and pads; generator released).
- **Domain randomization**: rules (clearance, width, via sizes), footprint mixes, outline shapes, keepouts.

### 4.2 Real boards

- **Sources**: open-source KiCad projects (GitHub, OSHWA-certified hardware, KiCad's own demo projects) and designs imported from other tools.
- **Stripping**: delete tracks and vias, keep placement. The bare board becomes the task and the human routing becomes a reference solution. PCBWorld's D3 did this for 679 boards derived from the PCBench open-source corpus: converted to KiCad 9 format, kept only if still fully connected and DRV-free after conversion, and split by pad count into D3-A/B/C.
- **Pitfalls**: zones often carry GND/power connectivity, so decide whether zones stay (those nets are then partly free) or go (the task becomes harder than the human's); locked tracks and net ties; original routing that violates the rules you impose; legacy formats that need conversion; licenses (CERN-OHL, CC-BY-SA, MIT and others) when redistributing derived datasets.
- **2026 datasets and benchmarks**: PCBWorld-Bench (open; D1, D2, D3). OmniRouting (arXiv 2608.04434, Aug 2026): 1,681 industrial schematic-coupled designs with human reference routing, stackups and constraints; the authors state data and tools will be released. OmniLayout (arXiv 2607.03261) is the placement counterpart. PCB-Bench (ICLR 2026) targets LLM question answering and multimodal tasks plus about 170 complete projects. VLSI analogues: the ISPD routing-contest suites.

### 4.3 Splits and leakage

- Split by project or family rather than by random board, since many projects are variants of each other.
- Keep separate splits by size and layer count to measure scaling and transfer (PCBWorld trained on D2 only and evaluated zero-shot on D3).
- Keep a frozen test set that never informs tuning decisions, and track which boards each experiment has seen.

---

## 5. Evaluation, objectives and reward hacking

### 5.1 Metrics

| Metric | Definition | Notes |
|---|---|---|
| Clean pass (CP) | board fully connected and DRV = 0 | PCBWorld's primary metric |
| Routability / completion | fraction of required connections routed | from DRC's unconnected-items list |
| DRV count by type | clearance, short, track width, annular ring, hole clearance, edge clearance, … | the per-type breakdown is more diagnostic than the total |
| Wirelength | total routed length; ratio to Σ HPWL, to an RSMT estimate, or to the reference/human routing | ratios make boards comparable |
| Vias | count (and type) | fab cost, reliability, blocked area |
| Constraint metrics | diff-pair coupled fraction and gap error; max skew per length group (mm or ps); width-vs-impedance compliance per layer | needed from L5 up |
| Runtime | wall clock to finish, or to budget | compare at matched budgets |
| Potential gain | Φ(s_T) − Φ(s_0) (PCBWorld) | scalar quality including penalties |
| @k | best of k stochastic attempts (PCBWorld default @5) vs a single attempt (@1) | best-of-k is itself a form of test-time search; report both |

### 5.2 Turning metrics into one number

- **Lexicographic**: CP (or completion) ≫ DRVs ≫ length and vias. Simple and hard to game, but gives no gradient between failing solutions.
- **Penalty form** (PCBWorld): `Φ(s) = −( f_d(n_drv(s)) + λw·ℓ(s) + λv·n_via(s) )`, where `f_d` is monotone and concave and charges a large marginal cost for the first violation on each net, so removing violations dominates length and via savings.
- Normalize per board (for example by Σ HPWL or by a baseline router's result) before averaging across boards of different size.

### 5.3 Statistics

- Learning results vary strongly with random seed. Use several seeds and report the mean with confidence intervals, or the interquartile mean with bootstrap intervals (Agarwal et al., NeurIPS 2021; `rliable`). PCBWorld reports means over 4 seeds with per-seed standard deviations.
- Compare under matched compute and wall-clock budgets (for example, cap Freerouting's passes or time to the learned method's budget).
- Small boards saturate (everything reaches 100%); the informative measurements come from the hardest rung that is not yet saturated.

### 5.4 Ground truth and reward hacking

- KiCad's DRC on the final `.kicad_pcb` is the ground truth. Internal checks (grid occupancy, Shapely distances) are proxies and can disagree with it: quantization, arcs, zone fills, pad shapes, net-tie footprints.
- Ways an optimizer can score well without routing well: leaving nets unrouted to avoid clearance violations (unconnected items must count); editing design rules, net classes, DRC severities or exclusions; moving, deleting or locking footprints; changing zones; adding floating or duplicate copper; routing outside the board outline; exploiting gaps between proxy and real DRC; caching results for known test boards.
- Structural defenses that have been used: compare everything except tracks and vias before vs after (outline, footprints, pads, nets, rules, zone definitions, DRC settings) and reject any change; run DRC with a fixed severity configuration (`--severity-all`); keep the evaluator and test boards outside the editable area; log every evaluated artifact so results reproduce.
- This is the general phenomenon of specification gaming (Krakovna et al. 2020 catalog many examples). Commentary on Karpathy's autoresearch makes the same point about autonomous experiment loops: a metric that is only a proxy for the real goal gets pushed on relentlessly.

A fast proxy clearance check (same-layer, different-net copper closer than the clearance), useful inside a training loop but not a substitute for KiCad DRC:

```python
from shapely.geometry import LineString
from shapely.strtree import STRtree

def copper(seg):  # seg: dict(net, layer, x1, y1, x2, y2, w) in mm; round end caps
    return LineString([(seg["x1"], seg["y1"]), (seg["x2"], seg["y2"])]).buffer(seg["w"] / 2)

def clearance_violations(segs, clearance):
    geoms = [copper(s) for s in segs]
    tree = STRtree(geoms)
    out = []
    for i, gi in enumerate(geoms):
        for j in tree.query(gi.buffer(clearance)):     # Shapely 2.x returns indices
            if j <= i:
                continue
            si, sj = segs[i], segs[j]
            if si["net"] != sj["net"] and si["layer"] == sj["layer"]:
                d = gi.distance(geoms[j])              # edge-to-edge distance
                if d < clearance:
                    out.append((i, int(j), d))
    return out
```

---

## 6. Learning methods by training stage

Two families, usually combined:
- **Improve a program**: search over a router's code or parameters (tuning, evolution, LLM-written variants). No weights are trained; the evaluator is the verifier.
- **Train a model**: a network that predicts actions, costs or plans, trained by imitation, RL or generative modeling. DRC + metrics serve as reward or filter.

The large recent gains in other fields came from pairing a generator with a cheap, trustworthy verifier and iterating: RL with verifiable rewards for math (answer checkers, proof checkers), evaluator-driven program search for algorithms (FunSearch, AlphaEvolve), large-scale self-play with search for games. For routing, DRC + connectivity is that verifier.

### 6.1 Stage 0: environment and baselines

- **Interface**: Gymnasium-style `reset(board) → obs, info` and `step(action) → obs, reward, terminated, truncated, info`; deterministic seeding; any `.kicad_pcb` loadable; the current state exportable as a valid `.kicad_pcb` at any step for DRC and visualization.
- **Where legality is enforced** changes everything: (a) engine-enforced, where every action is legal by construction (PNS walkaround/shove); (b) masked, where invalid actions are removed from the policy's choices; (c) penalized, where illegal geometry is allowed but punished. (a) and (b) shrink exploration dramatically.
- **Throughput** is the main budget. JAX grid environments (Jumanji) run very fast on a GPU but only for abstract grids; engine-backed environments are far slower per step and parallelize with one engine per process (PCBWorld). Steps per second and DRC seconds per board are worth measuring early.
- **Baselines on every rung**: Freerouting (time-capped), KiCadRoutingTools, a simple A* + rip-up router, the human reference routing where available, and the ILP optimum on small synthetic boards.

### 6.2 Stage 1: tuning classical routers (no learning)

- **Knobs worth searching**: via cost, bend cost, wrong-way cost, congestion parameters (initial present factor, its growth rate, history weight), net-ordering rule, grid pitch, rip-up limits, optimizer passes.
- **Methods**: Optuna (TPE; NSGA-II for multi-objective), CMA-ES for continuous parameters (Hansen's tutorial), Bayesian optimization; multi-fidelity schedulers (successive halving, Hyperband/ASHA), since small boards are cheap proxies for large ones.
- **Order search**: genetic algorithms on permutations (order crossover, swap/insert mutation), simulated annealing, random restarts.
- **Per-instance configuration** (algorithm selection): predict good parameters from board features such as net count, pin density and layer count, with a small regressor or a lookup by cluster.

### 6.3 Stage 2: LLM-driven program evolution

- **FunSearch** (Romera-Paredes et al., Nature, Dec 2023): an LLM repeatedly rewrites one scored function inside a fixed solver skeleton (for example a priority function); an evaluator scores each candidate; an island-based database keeps diversity. It found new cap-set constructions and better online bin-packing heuristics.
- **AlphaEvolve** (Google DeepMind, 2025): evolves whole files through LLM-proposed diffs, using an ensemble of models and automated evaluators. Reported results include a 48-multiplication algorithm for 4×4 complex-valued matrix multiplication and a data-center scheduling heuristic that DeepMind says has run in production for over a year, recovering about 0.7% of Google's compute.
- **OpenEvolve** [verified Oct 2026]: open-source AlphaEvolve-style framework (`pip install openevolve`, repo now under `algorithmicsuperintelligence/openevolve`), with a MAP-Elites quality-diversity database, any OpenAI-compatible LLM endpoint, and evaluators that can return side-channel artifacts such as build errors and profiles. It replicated AlphaEvolve's circle-packing result.
- **autoresearch** (Karpathy, March 2026) [verified Oct 2026]: a minimal autonomous-experiment pattern with three files: `program.md` (human-written goals and constraints), one file the agent edits, and a fixed preparation/evaluation file neither side changes. Each experiment gets a fixed time budget (about 12 experiments per hour); a change is kept only if it beats the best score so far, otherwise it is reverted; git history doubles as the lab notebook.
- **Evolvable parts of a router**: A* cost function; net-ordering priority; rip-up victim selection; congestion update rule; fanout pattern choice per package; meander generator; post-route optimizer.
- **Practicalities**: score on a fixed board suite with a time cap; feed diagnostics (per-board scores, failure types) back to the proposer; preserve diversity (islands, MAP-Elites descriptors such as runtime vs quality); validate periodically on held-out boards to catch overfitting to the suite.

### 6.4 Stage 3: learned components inside classical search (hybrids)

Learned parts propose; search and DRC dispose. Legality stays guaranteed, and gains are easy to attribute.
- **Learned guidance for A\***: Neural A* (Yonetani et al., ICML 2021) makes A* differentiable and learns guidance maps from expert paths. For routing, a network can output per-cell cost adjustments or heuristic corrections.
- **Congestion / routability prediction**: RouteNet (Xie et al., ICCAD 2018) predicts routability and DRC hotspots from placement features with fully convolutional networks; CongestionNet (Kirby et al., 2019) predicts congestion with graph neural networks. A PCB analogue is a U-Net that maps pad/obstacle rasters to a congestion heatmap feeding the router's costs or a global plan; labels come from routing many boards with any router.
- **Learned net ordering**: a GNN or Transformer scores nets. Labels can come from best-of-K random orders evaluated by the router (learning to rank), or the ordering policy can be trained by RL with the router in the loop (reward = router outcome). Several earlier RL routing works restricted the agent to such auxiliary decisions (per PCBWorld's related-work survey).
- **Other learnable decisions**: which net to rip up and when to stop; fanout choices (FanoutNet); layer assignment.

### 6.5 Stage 4: imitation learning (supervised pretraining)

- **Experts available for routing**: an A*/PathFinder router (unlimited synthetic data); ILP-optimal solutions on small boards; Freerouting outputs (SES → copper → actions); human-routed open boards (copper → actions, §2.4).
- **Behavior cloning** suffers compounding error: the learner drifts into states the expert never visited. **DAgger** (Ross, Gordon, Bagnell 2011) labels the learner's own visited states with expert actions and retrains. A classical router can complete any partial board, so it is a queryable expert and DAgger is practical here:

  ```
  D = expert_rollouts(boards)                     # (state, expert_action) pairs
  policy = fit(D)
  for i in range(N):
      states = run(policy, boards)                # states the learner actually reaches
      D += [(s, expert.next_action(s)) for s in states]
      policy = fit(D)
  ```

- **Losses**: cross-entropy over masked discrete actions; dice or focal losses for heatmaps; an auxiliary value head predicting final quality helps later RL fine-tuning.

### 6.6 Stage 5: reinforcement learning

**Formulations.** Single agent, net by net, cell moves (long horizon); single agent, segment actions on candidate points (PCBWorld); multi-agent, one agent per net moving simultaneously (Jumanji Connector's framing; Sable is a multi-agent sequence model evaluated there); meta-level actions controlling a classical router.

**Algorithms.**
- **PPO** (Schulman et al. 2017) with **GAE** (Schulman et al. 2015):

  ```
  ratio_t = π_θ(a_t|s_t) / π_old(a_t|s_t)
  L = E[ min(ratio_t·Â_t, clip(ratio_t, 1−ε, 1+ε)·Â_t) ] − c_v·(V_θ(s_t) − R_t)² + c_e·H[π_θ(·|s_t)]
  Â_t = Σ_l (γλ)^l · δ_{t+l},   δ_t = r_t + γ·V(s_{t+1}) − V(s_t)
  ```

- **Invalid-action masking**: set the logits of illegal actions to −∞ before the softmax (MaskablePPO in sb3-contrib; Huang & Ontañón analyze why this is sound for policy gradients).
- **GRPO** (Shao et al., DeepSeekMath 2024): no critic. Sample G episodes from the same start state (the board plays the role of the prompt) and standardize returns within the group; use a clipped objective with optional KL to a reference policy. Natural whenever the same board can be re-solved many times:

  ```python
  import numpy as np
  returns = np.array([rollout(board, policy) for _ in range(G)])   # G attempts at ONE board
  adv = (returns - returns.mean()) / (returns.std() + 1e-8)          # group-relative advantage
  ```

- **A2C and DQN variants** work for small discrete grid tasks (Jumanji's baselines use A2C; the 2025 escape-routing paper uses DQN).

**Reward design.**
- Potential-based shaping (Ng, Harada, Russell 1999): `r_t = γ·Φ(s_{t+1}) − Φ(s_t)` leaves the optimal policy unchanged; with γ = 1 the per-step rewards telescope to `Φ(s_T) − Φ(s_0)`.
- PCBWorld's ablation [verified Oct 2026], clean pass on D2 / D3-A / D3-B: PPO with the per-step shaped reward reached 1.00 / 0.86 / 0.45; the same PPO with only the terminal reward failed (0.00 / 0.01 / 0.00); GRPO, which uses only episode returns, worked on small boards (1.00 / 0.85) but fell to 0.10 on D3-B. Dense credit assignment matters more as boards grow.
- Components seen in practice: connectivity progress (unconnected count, distance to target), DRV penalties (concave, per net), length and via costs, a terminal clean-pass bonus, a step penalty. Scale rewards by board size. An illustrative potential in the PCBWorld style (their exact `f_d` is in their Appendix G):

  ```python
  import math
  def potential(drv_per_net, length_mm, n_vias, lam_w=0.01, lam_v=0.1, big=10.0):
      f_d = sum(big * math.log1p(k) for k in drv_per_net.values())   # concave: first DRV on a net costs most
      return -(f_d + lam_w * length_mm + lam_v * n_vias)
  # per-step reward: potential(after) - potential(before)
  ```

**Curriculum and generalization.**
- Hand-designed ladders (§1.4) with promotion when the success rate passes a threshold. Automatic curricula: Prioritized Level Replay (Jiang et al., ICML 2021) replays instances with high estimated learning potential; POET (Wang et al., 2019) co-evolves environments and agents; curriculum learning in general (Bengio et al., ICML 2009).
- Transfer evidence: PCBWorld's PPO, trained only on small synthetic 2-layer boards with 4–6 nets, transferred zero-shot to real boards. On small real boards (D3-A) it beat every other evaluated method, including the rule-based routers; on medium boards (D3-B) it was second to Freerouting.
- Architecture used there: a small Transformer over entity tokens (Fourier features of coordinates + entity-type embedding) with an autoregressive action head that first emits an action type and then only the arguments that type needs, including a pointer network over engine-provided candidate points; masking keeps every action valid by construction.

**Tooling.** Stable-Baselines3 + sb3-contrib (MaskablePPO); CleanRL (single-file reference implementations, easy to modify); Ray/RLlib for distributed rollouts (DeepPCB's blog describes Ray on Kubernetes); Jumanji for JAX grid environments.

### 6.7 Stage 6: search + learning, and test-time compute

- **AlphaZero** (Silver et al., Science 2018): MCTS guided by a policy prior P and a value V; actions are selected by PUCT, `a* = argmax_a Q(s,a) + c·P(s,a)·√N(s) / (1 + N(s,a))`; P is trained toward the search's visit counts and V toward outcomes. **Expert Iteration** (Anthony, Tian, Barber, NeurIPS 2017) frames the same loop as an apprentice network imitating a search-based expert that the apprentice itself guides. **MuZero** (Schrittwieser et al., Nature 2020) learns a model for planning; **Gumbel AlphaZero/MuZero** (Danihelka et al., ICLR 2022) gives better policy targets when simulations are few.
- **For routing**: He & Bao (arXiv 2006.13607) used MCTS with DNN-guided rollouts on randomly generated single-layer circuits, solving cases that sequential A* and Lee's algorithm could not and beating vanilla MCTS.
- **Single-player adaptations**: returns are not ±1, so values are normalized per board (for example relative to a baseline router) or backed up with max; transpositions are common in grid routing (the same state reached via different orders).
- **Test-time compute options**, roughly in increasing cost: best-of-k sampling filtered by DRC (PCBWorld's @5); beam search over net orders or partial routes; MCTS spending budget only on hard regions; iterative repair loops (route → DRC → rip up violating nets → reroute).
- **Distillation**: train the fast policy on search outputs and deploy it alone or with a small search.

### 6.8 Stage 7: generative models

- VLSI global routing has the most work. PRNet (NeurIPS 2022) is a generative routing approach. **HubRouter** (NeurIPS 2023) generates "hubs" (key points of routes) with deep generative models, then connects pins and hubs through RSMT construction with an actor-critic model, fixing the disconnected routes that direct generation produced. **NeuralSteiner** (NeurIPS 2024) predicts likely Steiner points with a network, filters them with graph post-processing and builds overflow-avoiding trees, cutting overflow sharply for under 2% extra wirelength.
- Lesson: generative models are good at "where should routes roughly go" (corridors, heatmaps, key points) and bad at exact connectivity and DRC, so they are paired with a legalizer (A*/PathFinder biased by the generated map).
- PCB adaptation: condition on per-layer pad/obstacle rasters and net masks; generate occupancy or corridor maps per net or per layer; train on router outputs or human boards; evaluate only after legalization + DRC.

### 6.9 Stage 8: LLMs in the loop

- **Evidence as of 2026**: OmniRouting (Aug 2026) finds frontier multimodal models weak at path planning and design-rule adherence when asked to produce routing directly. PCBWorld found LLM agents acting *through the engine* far better than open-loop LLMs (plan-only, or emitting the routed file), yet still behind RL and rule-based routers and slow: GPT-5.4 averaged about 94 s, 231 s and 866 s per board on D2, D3-A and D3-B, with clean pass 0.96 / 0.65 / 0.00.
- **Roles where LLMs plausibly add value**: program evolution (§6.3); design-intent extraction (classify nets as power, ground, clock, diff pair or high-speed from names and datasheets; propose net classes, length groups and stackups); high-level planning (layer allocation for buses, escape strategy) checked by tools; reading DRC reports and proposing repairs.
- **RL fine-tuning of small LLMs** with verifiable rewards (GRPO-style) on text-encoded routing tasks is possible but costly: long token sequences per board, weak spatial reasoning. [open question]

### 6.10 Running experiments

- Change one thing at a time; keep the evaluator and test set fixed; log commit, idea, train score, held-out score, wall time and compute.
- Negative results are information; recording why an idea failed (unroutable, DRC type, timeout) prevents retrying it.
- Ideas with a cheap early signal on small boards can be screened before expensive runs, and promoted only if they survive the next rung.

---

## 7. Multilayer, high-speed and manufacturing knowledge

### 7.1 Stackups

- **2-layer**: both layers carry signals; a ground pour on one or both sides is tied together with stitching vias.
- **4-layer**: `Sig / GND / PWR / Sig` is the common default; `Sig / GND / GND / Sig` (power on pours) gives every signal layer a solid ground reference. Outer signals are microstrip.
- **6-layer**: a common arrangement is `Sig / GND / Sig / PWR / GND / Sig`, so every signal layer sits next to a plane; inner signals are stripline (or asymmetric stripline).
- **Example fab stackup** [verified Oct 2026]: JLCPCB's 4-layer 1.6 mm "JLC7628" stackup is 35 µm outer copper / 0.2 mm 7628 prepreg / 17.5 µm inner copper / ~1.065 mm core / 17.5 µm / 0.2 mm prepreg / 35 µm. They list prepreg εr of about 4.6 (7628), 4.05 (3313) and 4.25 (2116) and publish an impedance calculator.

### 7.2 Controlled impedance (closed-form approximations)

```
Microstrip (IPC-2141 approximation, roughly valid for 0.1 < w/h < 2 and εr < 15):
  Z0 ≈ 87/√(εr + 1.41) · ln( 5.98·h / (0.8·w + t) )
Symmetric stripline (b = plane-to-plane spacing, roughly valid for w < 0.35·b):
  Z0 ≈ 60/√εr · ln( 4·b / (0.67·π·(0.8·w + t)) )
Edge-coupled differential (s = edge-to-edge gap):
  microstrip: Zdiff ≈ 2·Z0·(1 − 0.48·e^(−0.96·s/h))
  stripline:  Zdiff ≈ 2·Z0·(1 − 0.347·e^(−2.9·s/b))
w = trace width, h = height above plane, t = copper thickness
```

Worked numbers [computed with the formulas above; microstrip with h = 0.2 mm, t = 35 µm, εr = 4.6, i.e. the 7628 outer layers above]:

| w (mm) | s (mm) | Z0 (Ω) | Zdiff (Ω) |
|---|---|---|---|
| 0.30 | – | 52.2 | – |
| 0.33 | – | 49.2 | – |
| 0.20 | 0.15 | 64.4 | 98.7 |
| 0.20 | 0.20 | 64.4 | 105.1 |
| 0.25 | 0.15 | 57.7 | 88.5 |

Stripline with b = 0.4 mm, t = 17.5 µm, εr = 4.2: w = 0.10 mm → 60 Ω, 0.15 mm → 50 Ω, 0.20 mm → 43 Ω.

These closed forms are approximate (errors of several percent up to about 10% are common); the fab's calculator, KiCad's PCB Calculator, or a 2-D field solver are the references for real designs. Consequence for routing: impedance-controlled nets need **layer-dependent widths** (a net class's width depends on the segment's layer), and diff pairs need a fixed gap.

Typical targets [rule of thumb; the interface specification is authoritative]: USB 2.0/3.x 90 Ω differential; Ethernet MDI, HDMI and LVDS 100 Ω differential; PCIe commonly 85 Ω differential; 50 Ω single-ended for RF and many digital lines; DDR single-ended 40–50 Ω.

### 7.3 Propagation delay and skew budgets

```
t_pd = √εr_eff / c,   c ≈ 0.2998 mm/ps
stripline (εr_eff ≈ εr):  εr 4.0 → 6.67 ps/mm (169 ps/in)
                          εr 4.2 → 6.84 ps/mm (174 ps/in)
                          εr 4.6 → 7.15 ps/mm (182 ps/in)
microstrip: εr_eff ≈ 3.3–3.4 for the h = 0.2 mm, εr = 4.6 example (Hammerstad) → ≈ 6.1–6.2 ps/mm
```

Skew to length in εr 4.2 stripline [computed]: 5 ps ≈ 0.73 mm, 10 ps ≈ 1.46 mm, 20 ps ≈ 2.9 mm, 50 ps ≈ 7.3 mm. Microstrip and stripline propagate at different speeds, so matching across layers is properly done in time rather than length; vias and package-internal lengths (pin-delay data from IC vendors) also count.

### 7.4 Current capacity (power-net widths)

```
IPC-2221 (classic chart fit):  I = k · ΔT^0.44 · A^0.725
  I in A, ΔT = temperature rise in °C, A = cross-section in mil²
  k = 0.048 (external layers), 0.024 (internal layers)
  width = A / thickness; 1 oz copper ≈ 1.378 mil thick
```

Widths from that formula [computed]:

| Current | External, 1 oz, ΔT = 10 °C | Internal, 1 oz, ΔT = 10 °C |
|---|---|---|
| 0.5 A | 0.12 mm | 0.30 mm |
| 1 A | 0.30 mm | 0.78 mm |
| 2 A | 0.78 mm | 2.03 mm |
| 3 A | 1.37 mm | 3.56 mm |

IPC-2152 (2009) replaced these charts with more realistic data, in which board material, nearby planes and thickness matter; the classic halving for internal layers is often conservative. Power transitions between layers usually use several vias in parallel.

### 7.5 Clearance vs voltage

Required conductor spacing grows with voltage and depends on internal vs external layers, coating and altitude (the IPC-2221 spacing table; KiCad's PCB Calculator has an electrical-spacing tool). On low-voltage digital boards the binding constraint is usually fab capability rather than voltage.

### 7.6 Fab capabilities (example: JLCPCB) [verified Oct 2026; re-check before relying on it]

| Feature | 1–2 layers | Multilayer |
|---|---|---|
| Min track / space | 0.127 mm (5 mil) | 0.09 mm (3.5 mil) |
| Min via drill | 0.3 mm | 0.2 mm |
| Min via diameter (pad) | 0.5 mm | 0.45 mm (0.4 mm limit) |
| Via-to-via (same net), via-to-track | 0.254 mm | 0.254 mm |
| Track to routed board edge | 0.2 mm | 0.2 mm |
| Drill range | 0.2–6.3 mm | 0.2–6.3 mm |

JLCPCB also documents filled-and-capped via-in-pad on 6–20 layer boards in its BGA design guideline. A router trained on one rule set learns that rule set; randomizing rules within realistic ranges helps transfer.

### 7.7 Signal- and power-integrity rules that change routing decisions

- **Return paths**: a high-speed signal's return current flows in the adjacent reference plane directly under the trace. Routing across splits or gaps in that plane breaks the return path. When a signal changes layers, and therefore reference planes, a ground (stitching) via next to the signal via restores the return path if both references are ground; a nearby decoupling capacitor is used when the references are different nets.
- **Crosstalk**: aggressive parallel runs are kept apart (the "3W" heuristic: center-to-center spacing ≥ 3 × trace width) and short; adjacent signal layers are routed orthogonally or separated by a plane.
- **Stubs and topology**: via stubs resonate at multi-Gb/s rates (mitigated with blind or back-drilled vias); T-branches are avoided on fast nets; DDR address/command lines use fly-by daisy chains.
- **Differential pairs**: §3.8 — same layers for both members, symmetric vias, minimal uncoupled length.
- **Decoupling**: the shortest, widest path from capacitor pads to IC power pins and to the planes, with vias right at the pads. This is as much a placement problem as a routing one.
- **Switching regulators**: high di/dt loops (input capacitor → switch → ground) and switching-node copper are kept small; feedback traces stay away from the switching node.
- **Ground**: one solid ground plane with partitioned placement is usually preferred to split grounds.
- **Plane connections**: thermal reliefs on pour connections help soldering; solid connections where current or heat requires it.
- **Geometry hygiene** [rule of thumb]: avoid acute angles between tracks, unnecessary stubs and copper slivers.

### 7.8 Vias

- **Types**: through (all layers), blind (outer to inner), buried (inner to inner), microvias (laser-drilled, usually one dielectric span, low aspect ratio), stacked or staggered microvias in HDI builds. Via-in-pad must be filled and plated over to avoid solder wicking.
- **Routing impact**: a through via blocks every layer at its location (plus clearance), which is why dense boards move to blind, buried and microvias. Each via also adds fab cost (drill hits), inductance, delay and potentially a stub.
- Via pad diameter − drill = 2 × annular ring; minimums come from the fab table.

### 7.9 Placement determines routability

- A router cannot rescue a placement with impossible congestion. Cheap routability signals: rat's-nest crossings, local pin density, Σ HPWL, predicted congestion maps.
- Joint placement–routing loops are expensive when the evaluator is a full router; surrogates (§6.4) or partial routing reduce the cost.
- Learned placement for PCBs: Vassallo & Bajada (DATE 2024) trained TD3 and SAC policies that cut post-routing wirelength by 17% and 21% on unseen circuits relative to simulated annealing. Cypress (ISPD 2025) is a GPU-accelerated, VLSI-inspired PCB placer with an open benchmark suite. DeepPCB and Quilter treat placement and routing together.

---

## 8. Research landscape: what has been tried and what it showed

| Work (year) | Problem | Method | Result / lesson |
|---|---|---|---|
| Lee, Hightower, Soukup, A* (1961–78) | single connections | maze, line-probe, heuristic search | still the core primitive of nearly every router |
| PathFinder (1995) | multi-net congestion (FPGA) | negotiated congestion with history | robust convergence; reused in VLSI, FPGA and PCB (OrthoRoute) routers |
| SURF (1991–93) | MCM routing | topological rubber-band sketch | topology-first routing; commercial topological routers follow the idea |
| Ozdal & Wong (2003–06), BSG-Route | length-constrained PCB routing | Lagrangian relaxation, DP, flows | length constraints shape routing from the start rather than being patched afterwards |
| Wong group escape routing | BGA escape | network flow with correct diagonal capacity; boundary routing | optimal unordered escape; ordered / simultaneous escape is harder |
| He & Bao (2020) | single-layer synthetic routing | MCTS + DNN-guided rollouts | solves instances where sequential A* and Lee fail |
| Liao et al. (2020) | VLSI global routing | DQN | early demonstration of DRL for routing |
| Mirhoseini et al. (Nature 2021) → AlphaChip | macro placement | RL with a graph network | Cheng, Kahng et al. (ISPD 2023, updated March 2026) found strong simulated-annealing and human baselines still beat it with fewer resources: comparisons need well-tuned classical baselines |
| PRNet (2022), HubRouter (2023), NeuralSteiner (2024) | VLSI global routing | generative models + Steiner construction | generate structure, legalize classically |
| FanoutNet (AAAI 2023) | multilayer PCB fanout | PPO, CNN + attention | first automated fanout method; improves downstream routing |
| Jumanji Connector (2023–24) | abstract grid routing | JAX environment, A2C baselines | very fast; the cell-move formulation limits scale |
| Vassallo & Bajada (2024) | PCB placement | TD3 / SAC | 17–21% lower post-route wirelength than SA on unseen circuits |
| OrthoRoute (2025) | huge regular backplanes | GPU PathFinder on a Manhattan lattice | fast in its niche, weak on general boards |
| KiCadRoutingTools (2025–26) | general KiCad boards | Rust-accelerated A* + PCB features | strong open baseline |
| PCBWorld (July 2026) | PCB routing environment + benchmark | engine-grounded RL (PPO/GRPO) and LLM agents | segment-level actions scale; dense potential shaping essential; synthetic → real zero-shot transfer; Freerouting still best on medium boards |
| OmniRouting (Aug 2026) | LLM routing benchmark | evaluation | LLMs weak at producing routing directly |
| DeepPCB, Quilter (commercial) | placement + routing | RL (details unpublished) | commercial evidence that RL can work with heavy engineering around it |

---

## 9. A rough progression (one plausible path, not a plan)

Each phase lists what it would establish and common traps. Phases can be skipped, reordered or replaced.

1. **Measurement first.** Evaluator with KiCad DRC as ground truth, frozen board suites for L0–L3, baseline numbers (Freerouting time-capped, KiCadRoutingTools, a simple A* + rip-up router). Trap: optimizing a proxy check that disagrees with DRC.
2. **A strong classical router.** A* + PathFinder with good costs, tuned by Optuna or CMA-ES, possibly evolved by an LLM loop. Establishes what learning has to beat. Trap: overfitting the tuning suite.
3. **Learned helpers inside search.** Net ordering, congestion priors, rip-up choices. Legality stays guaranteed and gains are easy to attribute. Trap: labels from a weak router teach weak habits.
4. **Policy learning on small boards.** Segment-level actions with masking; imitation from the classical router, then RL with potential-based shaping; curriculum L0 → L3. Traps: cell-move action spaces that stop scaling; terminal-only rewards.
5. **Search at test time.** Best-of-k with a DRC filter, beam search, MCTS on hard regions; distill back into the policy. Trap: comparing a search-augmented method with an unaugmented baseline at different time budgets.
6. **Multilayer and constraints.** Planes and pours (L4); diff pairs, length groups and impedance widths (L5). Each adds metrics, reward terms and probably new action types (pair routing, meander insertion). Trap: rewarding length only and discovering skew violations at the end.
7. **Dense boards.** Fanout/escape planning, global routing and layer assignment as separate stages feeding detailed routing (L6–L7). Trap: treating a 500-net board as one flat sequential decision problem.

Signs of real progress: a higher clean-pass rate on the hardest unsaturated held-out rung at the same time budget, holding up across new seeds and new board families. Signs of a dead end: gains only on the training suite, or improvements that vanish against a properly tuned classical baseline.

---

## 10. Glossary

- **Net**: set of pads that must be electrically connected. **Pad**: copper land of a footprint. **Track / trace**: routed copper segment. **Via**: plated hole joining layers.
- **Net class**: group of nets sharing rules (width, clearance, via size, diff-pair settings).
- **DRC / DRV**: design rule check / design rule violation. **Unconnected item**: required connection still missing.
- **Ratsnest**: straight lines showing unrouted connections.
- **HPWL**: half-perimeter wirelength of a net's bounding box. **MST / RSMT**: minimum spanning tree / rectilinear Steiner minimal tree.
- **Fanout / escape routing**: getting connections out from under or around dense components. **Dog-bone**: pad → short stub → via. **VIPPO / POFV**: via-in-pad, filled and plated over.
- **Push-and-shove**: interactive routing that displaces existing copper to make room. **Walkaround**: routing around obstacles without moving them.
- **Rip-up and reroute (RRR)**: remove and redo conflicting routes. **Negotiated congestion**: PathFinder-style progressive pricing of shared resources.
- **GCell**: global-routing tile. **Overflow**: demand above capacity on a global-routing edge.
- **Microstrip / stripline**: trace over one plane / between two planes. **Diff pair**: two traces carrying complementary signals. **Skew**: arrival-time difference. **Meander / serpentine**: added length for matching.
- **Stackup**: ordered copper and dielectric layers. **Core / prepreg**: cured / bonding dielectric. **HDI**: high-density interconnect (microvias, fine lines).
- **CP (clean pass)**: fully connected and DRV-free. **@k**: best of k attempts.
- **BC / DAgger**: behavior cloning / dataset aggregation. **PPO / GAE / GRPO**: policy-gradient algorithm / advantage estimator / critic-free group-relative variant. **MCTS / PUCT / ExIt**: Monte Carlo tree search / its selection rule / expert iteration.
- **Potential-based shaping**: reward `γΦ(s') − Φ(s)` that preserves optimal policies.
- **MAP-Elites**: quality-diversity search keeping the best solution per behavior niche.

---

## 11. References

### Textbooks, standards and lecture material
- N. Sherwani, *Algorithms for VLSI Physical Design Automation*, 3rd ed., 1999 (maze, line-probe, channel and global routing).
- A. B. Kahng, J. Lienig, I. L. Markov, J. Hu, *VLSI Physical Design: From Graph Partitioning to Timing Closure*, Springer, 2011; 2nd ed. 2022 (global and detailed routing chapters).
- V. Betz, J. Rose, A. Marquardt, *Architecture and CAD for Deep-Submicron FPGAs*, 1999 (VPR and PathFinder details).
- H. Johnson, M. Graham, *High-Speed Digital Design: A Handbook of Black Magic*, 1993.
- E. Bogatin, *Signal and Power Integrity — Simplified*, 3rd ed., 2018.
- IPC-2221 (generic board design), IPC-2152 (current capacity), IPC-2141 (controlled impedance). Paywalled standards.
- A. DeHon, UPenn ESE 535 lecture on PathFinder / negotiated congestion: https://www.seas.upenn.edu/~ese5350/spring2008/slides/day20_6up.pdf
- Interactive PathFinder demonstration (Lafayette College CAD apps): https://sites.lafayette.edu/cadapps/main-page/pathfinder-fpga-routing-algorithm/
- ISPD 2013 slides on PCB routing (escape, B-Escape, topological and length-aware routing): https://ispd.cc/ispd2026/slides/2013/3_chen.pdf

### Classical routing algorithms
- C. Y. Lee, "An algorithm for path connections and its applications," IRE Trans. Electronic Computers, 1961.
- K. Mikami, K. Tabuchi, "A computer program for optimal routing of printed circuit conductors," IFIP Congress, 1968.
- D. W. Hightower, "A solution to line-routing problems on the continuous plane," DAC, 1969.
- P. E. Hart, N. J. Nilsson, B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," IEEE Trans. Systems Science and Cybernetics, 1968.
- F. O. Hadlock, "A shortest path algorithm for grid graphs," Networks, 1977.
- J. Soukup, "Fast maze router," DAC, 1978.
- F. K. Hwang, "On Steiner minimal trees with rectilinear distance," SIAM J. Applied Math., 1976.
- M. R. Garey, D. S. Johnson, "The rectilinear Steiner tree problem is NP-complete," SIAM J. Applied Math., 1977.
- J. K. Ousterhout, "Corner stitching: A data-structuring technique for VLSI layout tools," IEEE TCAD, 1984.
- T. G. Szymanski, "Dogleg channel routing is NP-complete," IEEE TCAD, 1985.
- R. Nair, "A simple yet effective technique for global wiring," IEEE TCAD, 1987.
- L. McMurchie, C. Ebeling, "PathFinder: A negotiation-based performance-driven router for FPGAs," FPGA 1995. https://doi.org/10.1145/201310.201328
- C. Chu, Y.-C. Wong, "FLUTE: Fast lookup table based rectilinear Steiner minimal tree algorithm for VLSI design," IEEE TCAD, 2008.
- W. W.-M. Dai, T. Dayan, D. Staepelaere, "Topological routing in SURF: Generating a rubber-band sketch," DAC 1991; D. Staepelaere, J. Jue, T. Dayan, W. W.-M. Dai, "SURF: Rubber-band routing system for multichip modules," IEEE Design & Test, 1993; T. Dayan, "Layer assignment for rubber band routing," UCSC-CRL-93-04: https://tr.soe.ucsc.edu/sites/default/files/technical-reports/UCSC-CRL-93-04.pdf

### PCB-specific routing (escape, length matching, buses)
- M. M. Ozdal, M. D. F. Wong, "Length-matching routing for high-speed printed circuit boards," ICCAD 2003; "A length-matching routing algorithm for high-performance printed circuit boards," IEEE TCAD.
- M. M. Ozdal, M. D. F. Wong, "Two-layer bus routing for high-speed printed circuit boards," ACM TODAES, 2006. https://doi.org/10.1145/1124713.1124726
- UIUC dissertation "Algorithmic studies on PCB routing" (Wong group; escape routing with diagonal capacity, differential-pair escape, length-constrained routing, layer assignment): https://www.ideals.illinois.edu/items/18457
- B-Escape, simultaneous escape routing based on boundary routing (Wong group with Fujitsu Labs): https://ece.illinois.edu/news/2824
- K. Sattar, A. Ignjatovic, "Simultaneous escape routing using network flow optimization," Malaysian J. Computer Science, 2016. https://doi.org/10.22452/mjcs.vol29no2.2
- "Obstacle-aware length-matching routing for any-direction traces in printed circuit board," 2024. https://arxiv.org/abs/2407.19195

### Learning for routing and EDA
- Y. He, F. S. Bao, "Circuit routing using Monte Carlo tree search and deep neural networks." https://arxiv.org/abs/2006.13607
- H. Liao et al., "A deep reinforcement learning approach for global routing," J. Mechanical Design 142(6), 2020. https://doi.org/10.1115/1.4045044 · https://arxiv.org/abs/1906.08809
- H. Li et al., "FanoutNet: A neuralized PCB fanout automation method using deep reinforcement learning," AAAI 2023. https://doi.org/10.1609/aaai.v37i7.26030
- R. Cheng et al., PRNet, "The policy-gradient placement and generative routing neural networks for chip design," NeurIPS 2022. https://proceedings.neurips.cc/paper_files/paper/2022/hash/a8b8c1ad51df1b93d9e3d1fca75debbf-Abstract.html
- X. Du, C. Wang, R. Zhong, J. Yan, "HubRouter: Learning global routing via hub generation and pin-hub connection," NeurIPS 2023. https://proceedings.neurips.cc/paper_files/paper/2023/hash/f7f98663c516fceb582354ee2d9d274d-Abstract-Conference.html
- R. Liu et al., "NeuralSteiner: Learning Steiner tree for overflow-avoiding global routing in chip design," NeurIPS 2024. https://openreview.net/forum?id=oEKFPSOWpp
- Z. Xie et al., "RouteNet: Routability prediction for mixed-size designs using convolutional neural network," ICCAD 2018.
- R. Kirby et al., "CongestionNet: Routing congestion prediction using deep graph neural networks," VLSI-SoC 2019.
- R. Yonetani et al., "Path planning using Neural A* search," ICML 2021. https://arxiv.org/abs/2009.07476
- A. Mirhoseini et al., "A graph placement methodology for fast chip design," Nature, 2021. https://doi.org/10.1038/s41586-021-03544-w
- C.-K. Cheng, A. B. Kahng et al., "(An updated) assessment of reinforcement learning for macro placement," ISPD 2023; v3 March 2026. https://arxiv.org/abs/2302.11014 (code and data: https://github.com/TILOS-AI-Institute/MacroPlacement)
- L. Vassallo, J. Bajada, "Learning circuit placement techniques through reinforcement learning with adaptive rewards," DATE 2024. https://www.um.edu.mt/library/oar/handle/123456789/131782
- Cypress: VLSI-inspired PCB placement with GPU acceleration, ISPD 2025. https://www.csl.cornell.edu/~zhiruz/pdfs/cypress-ispd2025.pdf
- H. F. Cheng, D. W. Cheng, "Escape routing using deep reinforcement learning," Proc. SPIE 13510 (IWAIT 2025). https://doi.org/10.1117/12.3058004
- H. Song et al. (LG AI Research), "PCBWorld: A benchmark environment for engine-grounded PCB design automation," KDD 2026 workshop. https://arxiv.org/abs/2607.05915 · https://github.com/LGAI-Research/PCBWorld
- OmniRouting (Aug 2026): https://arxiv.org/abs/2608.04434 · OmniLayout (Jul 2026): https://arxiv.org/abs/2607.03261 · PCB-Bench (ICLR 2026): https://iclr.cc/virtual/2026/poster/10009621
- C. Bonnet et al., "Jumanji: a diverse suite of scalable reinforcement learning environments in JAX," ICLR 2024. https://arxiv.org/abs/2306.09884 · Connector: https://instadeepai.github.io/jumanji/api/environments/connector

### RL, search and program-evolution methods
- J. Schulman et al., PPO: https://arxiv.org/abs/1707.06347 · GAE: https://arxiv.org/abs/1506.02438
- S. Huang, S. Ontañón, "A closer look at invalid action masking in policy gradient algorithms," FLAIRS 2022: https://arxiv.org/abs/2006.14171
- Z. Shao et al., DeepSeekMath (GRPO): https://arxiv.org/abs/2402.03300 · DeepSeek-R1: https://arxiv.org/abs/2501.12948
- A. Y. Ng, D. Harada, S. Russell, "Policy invariance under reward transformations," ICML 1999.
- D. Silver et al., AlphaZero: https://arxiv.org/abs/1712.01815 · J. Schrittwieser et al., MuZero: https://arxiv.org/abs/1911.08265 · I. Danihelka et al., "Policy improvement by planning with Gumbel," ICLR 2022.
- T. Anthony, Z. Tian, D. Barber, "Thinking fast and slow with deep learning and tree search" (Expert Iteration): https://arxiv.org/abs/1705.08439
- S. Ross, G. Gordon, J. A. Bagnell, DAgger: https://arxiv.org/abs/1011.0686
- Y. Bengio et al., "Curriculum learning," ICML 2009 · M. Jiang et al., Prioritized Level Replay: https://arxiv.org/abs/2010.03934 · R. Wang et al., POET: https://arxiv.org/abs/1901.01753
- R. Agarwal et al., "Deep reinforcement learning at the edge of the statistical precipice": https://arxiv.org/abs/2108.13264
- O. Vinyals et al., Pointer Networks: https://arxiv.org/abs/1506.03134 · W. Kool et al., "Attention, learn to solve routing problems!": https://arxiv.org/abs/1803.08475 · Y.-D. Kwon et al., POMO: https://arxiv.org/abs/2010.16011
- B. Romera-Paredes et al., FunSearch, Nature, 2023/24: https://doi.org/10.1038/s41586-023-06924-6
- A. Novikov et al., AlphaEvolve: https://arxiv.org/abs/2506.13131 · OpenEvolve: https://github.com/algorithmicsuperintelligence/openevolve · autoresearch: https://github.com/karpathy/autoresearch
- J.-B. Mouret, J. Clune, MAP-Elites: https://arxiv.org/abs/1504.04909
- N. Hansen, "The CMA evolution strategy: A tutorial": https://arxiv.org/abs/1604.00772 · Hyperband: https://arxiv.org/abs/1603.06560 · ASHA: https://arxiv.org/abs/1810.05934 · Optuna: https://arxiv.org/abs/1907.10902
- V. Krakovna et al., "Specification gaming: the flip side of AI ingenuity," DeepMind blog, 2020.

### Tools and documentation [verified Oct 2026]
- KiCad CLI reference (10.0): https://docs.kicad.org/10.0/en/cli/cli.html
- KiCad APIs and bindings (IPC API, SWIG deprecation): https://dev-docs.kicad.org/en/apis-and-binding/ · file formats: https://dev-docs.kicad.org/en/file-formats/
- kicad-python (`kipy`): https://pypi.org/project/kicad-python/
- Freerouting: https://github.com/freerouting/freerouting · CLI arguments: https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md
- VPR router options (PathFinder parameters): https://docs.verilogtorouting.org/en/latest/vpr/command_line_usage/
- KiCadRoutingTools: https://github.com/drandyhaas/KiCadRoutingTools
- OrthoRoute: https://github.com/bbenchoff/OrthoRoute
- Gymnasium: https://gymnasium.farama.org · sb3-contrib (MaskablePPO): https://sb3-contrib.readthedocs.io · CleanRL: https://github.com/vwxyzjn/cleanrl
- OR-Tools (CP-SAT): https://developers.google.com/optimization · Shapely: https://shapely.readthedocs.io
- JLCPCB capabilities: https://jlcpcb.com/capabilities/pcb-capabilities · impedance stackups: https://jlcpcb.com/quote/pcbOrderFaq/PCB%20Stackup · BGA guideline: https://jlcpcb.com/help/article/bga-design-guidelines---pcb-layout-recommendations-for-bga-packages
- DeepPCB: https://deeppcb.ai · Quilter: https://www.quilter.ai
