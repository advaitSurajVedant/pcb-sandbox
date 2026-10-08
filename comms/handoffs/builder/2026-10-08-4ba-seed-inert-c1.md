task: pcb-4ba  status: CLOSED
outcome: Freerouting 2.4.1 seems to expose no seed option (only PropertySeed class names in the compressed jar; inconclusive). Did not run FR (gate: v5-seeds status "killed or crashed", no exit code).
change: router/fr_keepout/__main__.py route() info now has seed_inert=True (comment cites pcb-4ba). Not run-tested; ast parse check was blocked by the sandbox. Candidate specs untouched.
effect: multi-seed specs measure load noise only (coldfire s0 = s1, T2 .8933). Informational, no eval change.
note: Pyright flags unused `os` import at line 11 (pre-existing, untouched).
open: pcb-q5i (P1) still open. Needs the lead to say whether "killed or crashed" opens the gate; then diagnosis can proceed (file diagnosis was never blocked).
next: lead decides the gate for pcb-q5i; builder then picks it up.
