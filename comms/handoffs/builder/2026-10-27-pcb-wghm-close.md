# pcb-wghm closed (E167 s3 code)
scripts/e167_train.py: logistic + MLP (torch) vs ratsnest-crossing baseline; leave-boards-out; flag --positive open_via|need_layer; prints gate count and writes runs/builder/e167/train.json. Test: tests/test_e167_train.py (4 pass). Dry on 3 boards: 5 s, 8 open_via on 1 board (gate fails, smoke only); need_layer gives 22 on 2.
Next: when the 150-board rows exist, run the script (apply the pre-ruled label rule), read the gate. Then pcb-43vc (E170).
