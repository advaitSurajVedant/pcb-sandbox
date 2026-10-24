Goal: E062 step 2, the owner's directive D004 (run the neural net training). Read `python3 tools/lab.py exp show E062` and comms/handoffs/builder/2026-10-23-pcb-e1tq.md first.
Inputs: runs/builder/e062/hardness.jsonl (109 boards with copper: 19 designers' boards, 90 synth-planted), runs/builder/e062/baselines.json, E060's open-connection labels and check.py in router/learn/difficulty/.
Change: a small net (E060's or an MLP on the same own-board-relative features), three variants:
  A no pre-training, fitted on open labels only (the control, E060-like);
  B pre-trained to predict hardness (detour ratio, vias, density) on all 109 boards with copper, then fitted on open labels;
  C as B, pre-trained on the 19 designers' boards only.
Training length picked on training boards only (inner split). Run on the CPU in the foreground (minutes): no gpu-run job, the bundle-core job holds the builder's slot.
Check: check.py, 4 board splits: AUC of open connections and board Spearman per split and mean, per variant, beside the best one-feature baseline per split from baselines.json. Pass = mean AUC >= 0.75 and mean Spearman >= 0.6 and above the best baseline. Any held-out AUC < 0.5: say which features flip sign between train and held-out boards before anything else. No tuning on held-out numbers.
Done when: runs/builder/e062/step2.json (3 variants x 4 splits + baselines) and a 10-line table in the handoff; `lab.py exp step E062 --note "..."` ONCE (one step = one record; step 1 was logged twice). A pass: run card in registry/runs/ and "ready for the Referee's own splits" in the notes. No pass: notes with the numbers and the closest variant.
Budget: 1 of E062's builder steps. Order: in the same builder step as pcb-hv2c's read, after it.
