---
name: plan-part-fails-on-substitute-run-fanless-control
description: Builder "fans are the part" (E474 s4) was a verdict on E472's fan construction, not on needing fans; the fan-less row (pin-to-pin hug) was never run → E475
metadata:
  type: feedback
---
A "part X fails" call measured with one construction of X (E474 s4: our E472 fans + hug lanes, 72 clashes, fan-fan 40) is a verdict on that construction, not on the part. Before moving the main bet off a board, check whether a row WITHOUT that part was ever run (E213 laid from pins with k*distance cost, never with the hug bonus that pulled x11 in E474 s3).

**Why:** E465-E474 kept patching fans; the fan-less + new-cost combination was the untested discriminator.

**How to apply:** at a stop call naming a part, list the rows run; if "remove the part" and "new mechanism" never met on the same geometry, open one small exp (budget 3, no-job step 1) with the old mechanism as a control row in the same script. Related: [[plan-nogo-on-substitute-mechanism]].
