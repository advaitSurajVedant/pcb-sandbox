"""pcb-cjgt step 4 PART 2 (informational): tidy-small-v1 ON run on the small boards + 2 controls, 560 s each."""
import runpy
import sys
B = open("runs/builder/tidy-small-v1/boards.txt").read().split()
sys.argv = ["tidy_v1_run.py", "runs/builder/tidy-small-v1/step4/on", "1000", "560", *B,
            "Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4", "AVR-ZIF-Programmer_AVR-ZIF-Prog"]
runpy.run_path("scripts/tidy_v1_run.py", run_name="__main__")
