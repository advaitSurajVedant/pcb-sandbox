"""Write eval/suites/smoke.json (smoke-v1) from the KiCad 9.0.8 demo boards. Run once; the manifest is then frozen.

Selection rule (applied to every demo under /usr/share/kicad/demos, see runs/suites/survey-demos.jsonl):
- eval.sexpr parses the board (drops RoyalBlue54L-Feather);
- the stripped input has 0 DRC errors under metrics.POLICY (drops microwave: 8 shorting_items between RF
  stubs and pads; RoyalBlue54L-NFC-Antenna: 2 copper_edge_clearance; tinytapeout-demo: 13 errors);
- not a duplicate of a kept board (drops multichannel_mixer-unrouted, same footprints as multichannel_mixer);
- under 10 MB (drops vme-wren, 69 MB: stress suite).
Level label (informational, never used by metrics): L2 if 2 copper layers and <= 10 nets; L3 if 2 layers;
L4 if 4 layers and <= 250 nets; else L7. `family` groups boards drawn from the same design.

CLI: python3 -m eval.suites.make_smoke   (prints one JSON line with the manifest sha256)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from eval import metrics
from eval.suites import build

DEMOS = Path("/usr/share/kicad/demos")
BOARDS = [  # id, path under DEMOS, family
    ("test_pads_inside_pads", "test_pads_inside_pads/test_pads_inside_pads.kicad_pcb", "test_pads_inside_pads"),
    ("custom_pads_test", "custom_pads_test/custom_pads_test.kicad_pcb", "custom_pads_test"),
    ("ecc83-pp", "ecc83/ecc83-pp.kicad_pcb", "ecc83"),
    ("ecc83-pp_v2", "ecc83/ecc83-pp_v2.kicad_pcb", "ecc83"),
    ("sonde_xilinx", "sonde xilinx/sonde xilinx.kicad_pcb", "sonde_xilinx"),
    ("pic_programmer", "pic_programmer/pic_programmer.kicad_pcb", "pic_programmer"),
    ("flat_hierarchy", "flat_hierarchy/flat_hierarchy.kicad_pcb", "pic_programmer"),
    ("stickhub", "stickhub/StickHub.kicad_pcb", "stickhub"),
    ("complex_hierarchy", "complex_hierarchy/complex_hierarchy.kicad_pcb", "complex_hierarchy"),
    ("multichannel_mixer", "multichannel/multichannel_mixer.kicad_pcb", "multichannel_mixer"),
    ("carte_test", "test_xil_95108/carte_test.kicad_pcb", "carte_test"),
    ("interf_u", "interf_u/interf_u.kicad_pcb", "interf_u"),
    ("kit-dev-coldfire", "kit-dev-coldfire-xilinx_5213/kit-dev-coldfire-xilinx_5213.kicad_pcb", "kit-dev-coldfire"),
    ("video", "video/video.kicad_pcb", "video"),
]
BUDGET = {"wall_s_per_board": 300, "seeds_if_stochastic": 3,
          "note": "same for champion and candidate; one board at a time on the referee machine"}


def level(st: dict) -> str:
    if st["copper_layers"] == 2:
        return "L2" if st["nets"] <= 10 else "L3"
    if st["copper_layers"] == 4 and st["nets"] <= 250:
        return "L4"
    return "L7"


def make(out_root=None) -> dict:
    root = Path(out_root) if out_root else build.OUT / "smoke"
    if root.exists():
        shutil.rmtree(root)
    boards = []
    for bid, rel, fam in BOARDS:
        src = DEMOS / rel
        made = build.make_case(src, root / bid)
        req = metrics.required_connections(root / bid / "input.kicad_pcb")
        if req["input_errors"]:
            raise build.SuiteError(f"{bid}: stripped input has DRC errors {req['input_error_types']}")
        boards.append({"id": bid, "level": level(made["stats"]), "family": fam, "source": str(src),
                       "source_sha256": build.file_hashes(src), "reference_sha256": made["reference_sha256"],
                       "input_sha256": made["input_sha256"], "reference": True,
                       "stats": made["stats"] | {"required": req["required"]}})
    m = {"suite": "smoke", "version": "smoke-v1", "role": "smoke", "evaluator": "e1", "kicad": "9.0.8",
         "budget": BUDGET,
         "build": "python3 -m eval.suites.build smoke (KiCad 9.0.8 resave of the source = reference; "
                  "input = eval.geom.strip_copper of the reference + its project files)",
         "selection": "eval/suites/make_smoke.py docstring", "boards": boards}
    build.manifest_path("smoke").write_text(json.dumps(m, indent=1) + "\n")
    return m


if __name__ == "__main__":
    mf = make()
    print(json.dumps({"boards": len(mf["boards"]), "levels": sorted({b["level"] for b in mf["boards"]}),
                      "sha256": build.sha256(build.manifest_path("smoke"))}))
