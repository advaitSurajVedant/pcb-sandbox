"""joint-search-v7 (pcb-auu0): open-guided placement variants. After the first full route of the best placement, parts
at the ends of the open required connections are moved a little (shift 1 and 2 steps in 4 directions, rotate 90 and
180 degrees); only variants that pass P0 are routed. A fixed part never moves. Opt-in (`--open-moves`)."""
from __future__ import annotations

import shutil
from pathlib import Path

STEP_MM = 1.0        # one shift step (the placer grid is 0.25 mm; a quarter-mm shift would not change the routing)
MAX_PARTS = 2        # parts that get variants
MAX_VARIANTS = 6    # variants in all
DIRS = [("e", 1, 0), ("w", -1, 0), ("s", 0, 1), ("n", 0, -1)]


def open_groups(req: dict, routed: dict) -> list[tuple[list[str], list[str]]]:
    """Per open required group: (pad keys outside its largest routed cluster, pad keys inside it)."""
    from eval import connectivity
    where = {}
    for gs in routed["nets"].values():
        for gi, g in enumerate(gs):
            for i in g:
                where[routed["pads"][i]["key"]] = (routed["pads"][i]["net"], gi)
    find = connectivity.matcher(where)
    out = []
    for g in req["groups"]:
        cl: dict = {}
        for k in g:
            m = find(k)
            cl.setdefault(("missing", k) if m is None else where[m], []).append(k)
        if len(cl) > 1:
            main = max(cl.values(), key=len)
            out.append(([k for v in cl.values() if v is not main for k in v], main))
    return out


def ref_of(key: str) -> str:
    return key.split("|")[1]


def candidates(opens, parts: list[dict], max_parts: int = MAX_PARTS) -> list[dict]:
    """Free parts at the ends of the opens, best first: most opens, then fewer pads. `opens` = [(stranded keys,
    main keys)]; a stranded part that is fixed hands over to the free parts of the main side."""
    byref = {p["ref"]: p for p in parts}
    score: dict[str, int] = {}
    for stranded, main in opens:
        ends = {ref_of(k) for k in stranded}
        free = {r for r in ends if byref.get(r, {}).get("free")}
        if not free:
            free = {ref_of(k) for k in main if byref.get(ref_of(k), {}).get("free")}
        for r in free:
            score[r] = score.get(r, 0) + 1

    def npads(p):
        v = p.get("var")
        return len(v[0]["pads"]) if v else 0
    order = sorted(score, key=lambda r: (-score[r], npads(byref[r]), r))
    return [byref[r] for r in order[:max_parts]]


def plans(part: dict, step: float = STEP_MM) -> list[tuple[str, tuple[float, float, float]]]:
    """Moves of one free part, best first: shift 1, rotate 90, rotate 180, shift 2. [] for a fixed part."""
    if not part.get("free"):
        return []
    x, y, r = part["x"], part["y"], part["rot0"]
    out = [(f"{part['ref']}-{n}1", (x + dx * step, y + dy * step, r)) for n, dx, dy in DIRS]
    out += [(f"{part['ref']}-r{a}", (x, y, (r + a) % 360)) for a in (90, 180)]
    out += [(f"{part['ref']}-{n}2", (x + 2 * dx * step, y + 2 * dy * step, r)) for n, dx, dy in DIRS]
    return out


def variant_plans(opens, parts, step: float = STEP_MM, max_variants: int = MAX_VARIANTS):
    """[(name, {uuid: (x, y, rot)})], round robin over the candidate parts, at most max_variants."""
    cands = candidates(opens, parts)
    lists = [[(n, {p["uuid"]: pl}) for n, pl in plans(p, step)] for p in cands]
    out = []
    i = 0
    while len(out) < max_variants and any(i < len(l) for l in lists):
        for l in lists:
            if i < len(l) and len(out) < max_variants:
                out.append(l[i])
        i += 1
    return out


def make_variants(inp, placed, fixed, routed_legal, wd, p0, step: float = STEP_MM,
                  max_variants: int = MAX_VARIANTS) -> list[tuple[str, Path]]:
    """Write the legal variants of `placed` under wd/open-<name>/placed.kicad_pcb; [(name, path)]."""
    from eval import connectivity
    from router.place import pcb_ops
    req = connectivity.required_of(inp)
    if req is None:
        return []
    opens = open_groups(req, connectivity.clusters(Path(routed_legal)))
    if not opens:
        return []
    parts = pcb_ops.dump(placed, fixed)["parts"]
    out = []
    for name, plan in variant_plans(opens, parts, step, 4 * max_variants):
        d = Path(wd) / f"open-{name}"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "placed.kicad_pcb"
        pcb_ops.write(placed, p, plan)
        for ext in (".kicad_dru", ".kicad_pro"):
            if Path(inp).with_suffix(ext).exists():
                shutil.copyfile(Path(inp).with_suffix(ext), p.with_suffix(ext))
        if p0(p):
            out.append((f"open-{name}", p))
        if len(out) >= max_variants:
            break
    return out
