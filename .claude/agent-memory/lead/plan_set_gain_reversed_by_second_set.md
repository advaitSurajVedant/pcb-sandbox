---
name: plan-set-gain-reversed-by-second-set
description: A gain on the first board set (t1-t3) can be reversed by the second set (q); never call a version a gain in STATUS until every board set is in (v72 -11 on 7 boards, +20 on the other 7)
metadata:
  type: feedback
---
v72 (via cost 25) looked like -11 opens on the 7 t-boards (Aleste 25->13); the 7 q-boards then showed 120-channel 11->28, PSLab 9->12, pwm 4->6: 14 boards ~90 v 80.
**Why:** STATUS had told the owner "26-27 against 37-38" before the q set ran; the price change has a sign per board.
**How to apply:** report per-set numbers as partial until all sets are in; for a global setting change, check the boards near designer via parity (120-ch, karabas, PSLab) before calling it. Oracle per-board pick then a pre-routing feature diag (E563) is the next cheap step. See [[plan-job-done-idle-after-cut-step]].
