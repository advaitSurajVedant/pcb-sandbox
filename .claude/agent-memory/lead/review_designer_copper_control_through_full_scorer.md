---
name: review-designer-copper-control-through-full-scorer
description: REVIEW: designer copper through the FULL scorer is the release canary (connectivity alone passed); when it fails, split errors into copy faults vs stricter rules, rule from the contract
metadata:
  type: project
---
On 2026-10-14 (REVIEW c20261014-221729) e9's control "designer copper reads fully connected, 91 of 91" held at step 2-i, but at 2-ii the same copper through metrics.tiers with the per-board rule set read T3 385 and T2 .28 after pruning on AmpOne. The "designer's own errors" list was built from the unrouted board, so none of the designer's copper errors were forgiven.

Second use (REVIEW c20261014-223635, pcb-nxfh on 11 boards): 1928 of 3200 errors were copy faults (stale stored zone fills; kicad-cli 9.0.8 drc does not refill) and 3 were copper on pads the input leaves netless. 1266 were stricter rules (fab minimums, KiCad 9 checks, class width as a minimum, plus 122 from KiCad defaults the conversion wrote, misread as "board's own"). I ruled it without the human: the contract says the designer lists come from the unrouted placement, so designer copper is a plumbing check, not a bar. I kept the stricter rules, fixed the misread, ordered a refill before every check and redid the control as a new step 2b-0.

Third use (REVIEW c20261014-225952, 2b-0a): after the refill AmpOne read 12 errors instead of 385, but T0 (integrity) read false: the transplant adds the designer's zones, which the router's input lacks, and integrity forbids added zones. I ruled R4: report T0 as computed; for the control's pass, T0 is met when the only differences are zones the transplant added (uuid not in the input); give the clean count both ways; a canary should have T0 true as computed.

Fourth use (REVIEW c20261014-232323, 2b-0b on 91 boards): R3 failed on the copy again. Copying nets by name breaks on auto-named nets, and a majority vote per raw net breaks where one raw net spans several suite nets. Ruled R5: map nets per copper cluster, drop clusters that span 2+ suite nets and report them. The per-band split mattered more than the overall pass: clean on 10 of 38 small, 0 of 31 medium, 0 of 22 large. My stop trigger was "0 overall", so it didn't fire. Before treating stricter rules as a reachability question for the human, check that the rule sets apply program.md's own loosening (fine-pitch pins), ruled R6.

**Why:** a connectivity check skips the legality pruning. Only the full scorer path shows whether the clean rule is reachable at all.
**How to apply:** when you spec a scorer release, require the designer's routed board scored end to end as a canary. When it fails, put the error-type measure first and hold the record. Then rule class by class from program.md's text, and grep the scorer's standing policy (metrics.POLICY) before you change a severity. Make the control's pass rule "no copy fault, every error in a ruled class", plus a reported count of the designer boards that read clean. Before speccing a transplant control, name how each tier reads it (T0 especially: what does the transplant add that a router may not?). See [[review-count-condition-needs-stored-detail-key]].
