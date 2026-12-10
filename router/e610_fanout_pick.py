"""E610: route again with fanout only after an unclean v74 route, keep the better by (opens, shorts, rule errors).

Switch: env PCB_E610_FANOUT_PICK=1 (off unless set; nothing else imports this module, so v74 runs are unchanged).
The second route is router.fr_keepout.v75 (= v74 + PCB_E579_FANOUT=1, nothing else). Its fanout vias come out with a
drill a hair under the board minimum (bobc 0.3040 v 0.3048): fix_via_drill raises any via drill below the minimum to
min + DRILL_PAD before the second route is scored.
Rows are dicts with opens, shorts, drc (rule errors not in the input board; None counts worst)."""
import os
import re

SWITCH = "PCB_E610_FANOUT_PICK"
DRILL_PAD = 0.001   # mm over the board minimum, so a rounding of the stored value cannot land under it
_BIG = 10 ** 9


def enabled():
    return os.environ.get(SWITCH) == "1"


def clean(r):
    return r.get("opens") == 0 and not r.get("shorts") and not r.get("drc")


def badness(r):
    """(opens, shorts, rule errors), lower is better; a missing number counts worst."""
    return tuple(_BIG if r.get(k) is None else r[k] for k in ("opens", "shorts", "drc"))


def pick(first, second):
    """Keep first if it is clean or the second is not strictly better. Returns (kept, 'first'|'second')."""
    if clean(first) or not badness(second) < badness(first):
        return first, "first"
    return second, "second"


_VIA = re.compile(r"(\(via\b.*?\(drill )([0-9.]+)(\))", re.S)


def fix_via_drill(text, min_drill):
    """Raise every via drill under min_drill to min_drill + DRILL_PAD. Returns (new text, vias changed)."""
    n = [0]

    def sub(m):
        d = float(m.group(2))
        if d < min_drill + 1e-9 and d < min_drill + DRILL_PAD - 1e-9:
            n[0] += 1
            return m.group(1) + ("%.4f" % (min_drill + DRILL_PAD)) + m.group(3)
        return m.group(0)
    return _VIA.sub(sub, text), n[0]


def run(first_row, second_route_fn, fix_fn=None):
    """first_row: the scored v74 route. If it is not clean and the switch is on, call second_route_fn() -> row (the
    fanout route, drill fixed by fix_fn inside it), keep the better. Returns (kept row, rows)."""
    if not enabled() or clean(first_row):
        return first_row, [first_row]
    second = second_route_fn()
    kept, which = pick(first_row, second)
    return kept, [first_row, dict(second, kept=(which == "second"))]
