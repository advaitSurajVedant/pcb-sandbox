cd /home/advait/pcb-sandbox/runs/eval
for r in fr-keepout@v40-e14-c1 e190@v1-e14-c1; do
 for b in beast-phat_beast-phat deskbot_breakout kitspace_flypi; do
  d=$r/dev-v2-rs2/pcbench__$b/s0
  echo $r $b; ls $d | tr '\n' ' '; echo
 done
done
tail -5 e190@v1-e14-c1/dev-v2-rs2/pcbench__kitspace_flypi/s0/candidate.log
cmp e190@v1-e14-c1/dev-v2-rs2/pcbench__kitspace_flypi/s0/input.kicad_pcb fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__kitspace_flypi/s0/input.kicad_pcb && echo same input
