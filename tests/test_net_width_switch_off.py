"""pcb-wtku part 2 (partial): widen_ses_to_class is the only place v25 changes session bytes.

The switch-off path in route() / reroute() is inline code that starts Freerouting (route(): `keepout.clamp_ses` then
`if reroute.NET_WIDTH:` inside the function that runs the jar; reroute(): same inside reroute()), so the full
byte-identity test through the session handling cannot be called without Freerouting. What is tested here:
(a) a session whose wires already have the class width comes back byte-identical with count 0;
(b) control: a wire narrower than its class width is widened, bytes differ, count 1, other nets untouched.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import keepout  # noqa: E402

DSN = """(pcb x (resolution um 10)
  (network
    (class default A B (circuit (use_via v)) (rule (width 254) (clearance 1500)))
  ))"""

SES_OK = """(session x (routes (resolution um 10) (network_out
  (net A (wire (path F.Cu 2540 0 0 100 0)))
  (net B (wire (path F.Cu 2540 0 10 100 10)))
)))"""
SES_THIN = SES_OK.replace("(net A (wire (path F.Cu 2540", "(net A (wire (path F.Cu 2498")


def test_class_width_session_is_unchanged():
    out, n = keepout.widen_ses_to_class(SES_OK, DSN)
    assert n == 0 and out == SES_OK


def test_thin_wire_is_widened_control():
    out, n = keepout.widen_ses_to_class(SES_THIN, DSN)
    assert n == 1 and out != SES_THIN
    assert "(path F.Cu 2540 0 0 100 0)" in out
    assert "(net B (wire (path F.Cu 2540 0 10 100 10)))" in out
