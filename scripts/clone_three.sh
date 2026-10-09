#!/bin/sh
cd "$(dirname "$0")/../runs/tmp/clones" || exit 1
git clone -q --depth 1 https://github.com/BeagleBoard/PocketBeagle BeagleBoard__PocketBeagle
git clone -q --depth 1 https://github.com/greatscottgadgets/hackrf greatscottgadgets__hackrf
git clone -q --depth 1 https://github.com/OLIMEX/ESP32-POE OLIMEX__ESP32-POE
ls
