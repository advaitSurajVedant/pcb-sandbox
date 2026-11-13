R=runs/eval/fr-keepout@v69-e14-c1/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield/s0/fr-work
B=runs/builder/e524/s3/work/s2-base-OpenHardwareExG_Shield_OpenHardwareExG_Shield/fr-work
sha256sum $R/board.dsn $B/board.dsn $R/board.kicad_dru $B/board.kicad_dru | cut -c1-12
diff $R/board.dsn $B/board.dsn | wc -l
diff $R/board.dsn $B/board.dsn | head -16 | cut -c1-200
