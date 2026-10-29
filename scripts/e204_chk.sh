cd /home/advait/pcb-sandbox
for b in kitspace_PSLab kitspace_120-channel-test-board; do for a in oracle random; do
uv run python router/fr_keepout/e204_vias.py pcbench__$b $a runs/builder/e204/chk/$b-$a 2>&1 | tail -3
done; done
