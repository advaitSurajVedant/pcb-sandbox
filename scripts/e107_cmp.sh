cd /home/advait/pcb-sandbox
for t in nocut vias; do
  echo "== $t"
  for b in PSLab karabas-nano P8000; do tail -1 runs/builder/e101_${t}_$b.log | cut -c1-300; done
  python3 scripts/e101_rejects.py $t | tail -6 | cut -c1-300
done
