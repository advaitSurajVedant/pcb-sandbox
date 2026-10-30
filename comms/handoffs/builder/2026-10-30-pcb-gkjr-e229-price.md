# Handoff: pcb-gkjr (E229 step 4 of 5), closed; pcb-q6fd (E228 launch), closed
Priced the 13 P8000 bundle swaps. No router change, no flag built.

- price = opens - 8. PA0-7 bus (8 nets, 24 of our vias) costs ~19.5 of the 25 gap (S1/S2: 21, 18). Next: PC5-7 11, PC0-4 9, ASTB/D2-5 8. Others 0-6.
- No swap void (no new shorts/clearance). Same-input pairs differ by up to 3 opens (noise ~ +-1.5).
- Confound: price follows dropped designer nets (PA drops 16 nets, 2.9 m) as well as our via count; PC5-7 breaks the via pattern. Cannot tell "our PA laying is bad" from "re-routing 16 nets is hard".
- Flag not built: the lead's one-layer/0-vias guess rests on one bundle only. Lead decides: cheap static PA check (our 24 vias vs designer PA path and dropped-net corridor), or a control swap, or stop E229.
- E228: launched job e228use-20261030-040330 (120-channel, PSLab, model arm). Read-out task pcb-hv9y deferred +1h; not looked at yet.

Files: runs/builder/e229d/price.md (table, share, trait).
