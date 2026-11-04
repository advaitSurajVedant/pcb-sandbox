#!/bin/sh
cd /home/advait/pcb-sandbox
python3 router/e356_sw.py --arms SW1 --boards karabas-nano_karabas-nano-revB,zx-sizif-512-ext_sizif512ext,kitspace_XassetteAsterisk,poncho_fpga_fpga-dongle 2>&1 | tail -3
