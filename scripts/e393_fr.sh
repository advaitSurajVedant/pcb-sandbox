#!/bin/sh
# usage: e393_fr.sh dsn tag [n]  -> runs FR 1 pass in runs/builder/e393/<tag>, prints start count + unrouted list
cd /home/advait/pcb-sandbox
w=runs/builder/e393/$2
mkdir -p $w
cp $1 $w/c.dsn
rm -f $w/c.ses
(cd $w && timeout 280 /home/advait/pcb-sandbox/tools/freerouting -de c.dsn -do c.ses -mt 1 --router.job_timeout=00:00:40 --router.fanout.enabled=false > fr.log 2>&1)
grep -o "started with [0-9]* unrouted nets" $w/fr.log | head -1
sed -n '/could not be routed/,/Auto-routing stage completed/p' $w/fr.log | grep -E "^ +- " | head -${3:-20}
