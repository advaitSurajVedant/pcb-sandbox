#!/bin/bash
# E458 toy: as E329 toy but wire type protect vs fix vs normal
cd /home/advait/pcb-sandbox; D=runs/builder/e458/toy; mkdir -p $D
for ty in normal protect fix; do
  tys=""; [ $ty != normal ] && tys="(type $ty)"
  sed "s|(wiring )|(wiring (wire (path F.Cu 200 2000 -10000 18000 -10000)(net Y)$tys) (wire (path B.Cu 200 2000 -10000 18000 -10000)(net Y)$tys))|" runs/builder/e295/toy/v4.dsn > $D/$ty.dsn
  timeout 120 tools/freerouting -de $D/$ty.dsn -do $D/$ty.ses -mp 10 > $D/$ty.log 2>&1
  echo "$ty rc=$? ses=$(ls $D/$ty.ses 2>/dev/null)"
done
for t in normal protect fix; do
  echo "== $t"
  grep -iE "unrouted|shove|unknown|error|warn|protect" $D/$t.log | head -4
  grep -E "\(net |\(path|\(via" $D/$t.ses | tr -s ' ' | head -12
done
