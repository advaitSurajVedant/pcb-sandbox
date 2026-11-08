for L in 1 2 3 4; do PCB_E448=1 PCB_E448_LEAD=$L /usr/bin/python3 scripts/e448_s4.py karabas-nano 2>&1 | tail -1; done
