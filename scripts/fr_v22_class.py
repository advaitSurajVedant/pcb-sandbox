"""pcb-djlh check 2: which stored v21 boards the v22 switch treats (strict class). No routing.
Uses router.fr_keepout.keepout.mask_clearance_floor on runs/eval/fr-keepout@v21-e6-aa1/{dev-v2,dev}/<board>/s0/."""
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.fr_keepout import keepout  # noqa: E402

out = {}
for suite, sub in (("dev-v2", "dev-v2"), ("dev-v1", "dev")):
    base = R / f"runs/eval/fr-keepout@v21-e6-aa1/{sub}"
    treated, n, missing = {}, 0, []
    for w in sorted(base.glob("*/s0")):
        n += 1
        dsn = w / "fr-work/board.dsn"
        if not dsn.exists():
            missing.append(w.parent.name)
            continue
        f = keepout.mask_clearance_floor(dsn.read_text(errors="replace"), keepout.pad_to_mask_mm(w / "input.kicad_pcb"))
        if f:
            treated[w.parent.name] = round(f, 4)
    out[suite] = {"boards": n, "no_dsn": missing, "treated": treated}
(R / "runs/builder").mkdir(parents=True, exist_ok=True)
(R / "runs/builder/fr_v22_class.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: {"boards": v["boards"], "no_dsn": len(v["no_dsn"]), "treated": v["treated"]} for k, v in out.items()}, indent=1))
