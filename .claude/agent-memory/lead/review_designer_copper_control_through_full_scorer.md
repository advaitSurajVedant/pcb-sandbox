---
name: review-designer-copper-control-through-full-scorer
description: REVIEW: designer copper through the FULL scorer is the release canary (connectivity alone passed); when it fails, split errors into copy faults vs stricter rules, rule from the contract
metadata:
  type: project
---
On 2026-10-14 (REVIEW c20261014-221729) e9's control "designer copper reads fully connected, 91 of 91" held at step 2-i, but at 2-ii the same copper through metrics.tiers with the per-board rule set read T3 385 and T2 .28 after pruning on AmpOne. The "designer's own errors" list was built from the unrouted board, so none of the designer's copper errors were forgiven.

Second use (REVIEW c20261014-223635, pcb-nxfh on 11 boards): 1928 of 3200 errors were copy faults (stale stored zone fills; kicad-cli 9.0.8 drc does not refill) and 3 were copper on pads the input leaves netless. 1266 were stricter rules (fab minimums, KiCad 9 checks, class width as a minimum, plus 122 from KiCad defaults the conversion wrote, misread as "board's own"). I ruled it without the human: the contract says the designer lists come from the unrouted placement, so designer copper is a plumbing check, not a bar. I kept the stricter rules, fixed the misread, ordered a refill before every check and redid the control as a new step 2b-0.

**Why:** a connectivity check skips the legality pruning. Only the full scorer path shows whether the clean rule is reachable at all.
**How to apply:** when you spec a scorer release, require the designer's routed board scored end to end as a canary. When it fails, put the error-type measure first and hold the record. Then rule class by class from program.md's text, and grep the scorer's standing policy (metrics.POLICY) before you change a severity. Make the control's pass rule "no copy fault, every error in a ruled class", plus a reported count of the designer boards that read clean. See [[review-count-condition-needs-stored-detail-key]].
