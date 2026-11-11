"""E509 (default off): one bundle's nets in their own net class, for the class-rule measurement.
PCB_E509=<json file with nets and layer>, PCB_E509_MODE=layer (class limited to that layer) | ctrl (new class, same
rules, no layer limit). Freerouting 2.4.1 NetClass has no via cost, so there is no per-class via arm."""
from __future__ import annotations

import json
import re

from router.fr_keepout import e142_layers


def apply(text: str, spec_path: str, mode: str) -> tuple[str, dict]:
    spec = json.load(open(spec_path))
    plan = dict((n, spec["layer"]) for n in spec["nets"])
    new, stats = e142_layers.apply(text, plan)
    if mode == "ctrl":
        new = re.sub(r"\n\s*\(use_layer [^)]*\)", "", new)
    stats["mode"] = mode
    stats["layer"] = spec["layer"]
    return new, stats
