task: pcb-smbl [E076] status: closed
did: check (a) PASS on held-back authors: 2x model 0.822 vs baseline 0.635 (+0.187, bar +0.10); 1x 0.668 vs 0.414.
check (b), 17 hard dev-v2 boards, w=1.0 (informational): overfull edges 350 prior-on vs 424 off; connections given room 684 vs 692.
Aleste-520EX 203->126; a few boards slightly worse (karabas-nano 96->101, bobc_matrix_clock 8->11).
files: runs/builder/e076/check_b_t1.json (copy of b/summary_t1.json), runs/builder/e076/train/t1/{check_a.json,model.pt}.
lab: E076 step logged (6 of 9).
next: pcb-ra5x (put the corridor into the traffic-plan route job, dry-run on 2 boards); the lead specs the Referee route job from these numbers.
