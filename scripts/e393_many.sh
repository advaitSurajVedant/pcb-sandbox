#!/bin/sh
# base vs snapped (tol 1um) FR start count for several clipped identity DSNs
cd /home/advait/pcb-sandbox
for c in Nunchuk/w1 PSLab/w0 karabas-nano/w0 Aleste/w0; do
  t=$(echo $c | tr / _)
  src=runs/builder/e391s2/ident/work/$c/c.dsn
  echo "== $c"
  /usr/bin/python3 scripts/e393_snap.py $src runs/builder/e393/$t.snap.dsn 1.0
  echo -n "base: "; scripts/e393_fr.sh $src ${t}_base 0
  echo -n "snap: "; scripts/e393_fr.sh runs/builder/e393/$t.snap.dsn ${t}_snap 0
done
