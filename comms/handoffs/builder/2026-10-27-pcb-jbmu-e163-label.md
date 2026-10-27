# pcb-jbmu closed (E163 step 1): label check
Informational.
- scripts/e163_check.py -> runs/builder/e163/s1.json. E145 call vs seed-0 plan outcome, per connection (pads-1): disagreement ExG 37.6%, karabas 9.0%, P8000 2.6%. PSLab not measurable (feature parse gave 5 of 114 nets; the fixture's layer names F.Cu-L1 break it; 20.8% on those 5).
- Pre-ruled rule (connections): 1 of 3 measurable boards, so STOP. By net count it is ExG 41.8%, karabas 30.1%, P8000 9.7%, which would be GO. I could not run `lab.py exp stop` (lead only); E163 step 1 is counted. The lead decides STOP or GO.
- Disagreement is one-sided: model-yes nets the plan does not lay (the plan lays only bundles, so partly plan scope, not label). Model-no nets are laid in 0-12% of orders, model-yes in 27-70%. Autopsy wires opens blamed on model-yes nets: PSLab 9 of 13, karabas 6 of 20.
- Still ready: pcb-x9s0 (E156); its full run waits for the job slot (about 03:40 UTC).
