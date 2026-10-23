#!/bin/sh
# adds step 5 rows for the 3 boards step 6 did not rerun, then builds step6/table.md
cd /home/advait/pcb-sandbox/runs/builder/bundle-core
sed -i '/^DONE$/d' step6/e2e_rows.txt
grep 'pcbench__4_digit' step5/e2e_rows.txt | tail -1 >> step6/e2e_rows.txt
grep 'pcbench__NiMH' step5/e2e_rows.txt | tail -1 >> step6/e2e_rows.txt
grep 'pcbench__PCB_serie' step5/e2e_rows.txt | tail -1 >> step6/e2e_rows.txt
cd /home/advait/pcb-sandbox
python3 scripts/bundle_core_table5.py runs/builder/bundle-core/step6/e2e_rows.txt runs/builder/bundle-core/step6/table.md
cat runs/builder/bundle-core/step6/table.md
