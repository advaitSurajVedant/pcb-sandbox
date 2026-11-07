import sys; sys.path.insert(0, ".")
from pathlib import Path
from eval import sexpr
R = Path.home() / "pcb-data/pcbench"
for n in ("OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm-2420-lus_pwm-2420-lus", "mppt-2420-hc_mppt-2420-hc"):
    t = sexpr.parse_file(R / n / "unrouted.kicad_pcb")
    fp = [x for x in t if isinstance(x, list) and sexpr.head(x) in ("footprint", "module")]
    print(n[:10], len(sexpr.children(t, "net")), len(fp))
