cd /home/advait/pcb-sandbox
for a in "OpenHardwareExG 2" "OpenHardwareExG 3" "Horticulture 3" "P8000 1"; do
  set -- $a
  timeout 300 /usr/bin/python3 scripts/e069_run.py $1 $2 1 2>&1 | tail -1 | cut -c1-260
done
