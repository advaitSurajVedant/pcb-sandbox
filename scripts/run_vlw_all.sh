#!/bin/sh
for i in 2 3 4 5 6 7 8 9; do scripts/run_vlw_batch.sh $i | tail -1 >> runs/tmp/vlw-batches.log; done
