#!/bin/sh
# sparse shallow clone of hackrf (only hardware/operacake + root files) into runs/tmp/clones/
cd /home/advait/pcb-sandbox/runs/tmp/clones || exit 1
rm -rf greatscottgadgets__hackrf
git -c http.version=HTTP/1.1 clone -q --depth 1 --filter=blob:none --sparse \
  https://github.com/greatscottgadgets/hackrf greatscottgadgets__hackrf || exit 1
git -C greatscottgadgets__hackrf sparse-checkout set hardware/operacake
ls greatscottgadgets__hackrf greatscottgadgets__hackrf/hardware/operacake
