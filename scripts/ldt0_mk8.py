"""Make router/ldt0_step8_job.py from ldt0_step6_job.py (designer groups, 5 boards)."""
from pathlib import Path

r = Path(__file__).resolve().parents[1]
s = (r / "router/ldt0_step6_job.py").read_text()
s = s.replace("step6", "step8").replace("step 6", "step 8")
s = s.replace('--group-source same_part, on the 14\nval boards of dev-v2.',
              '--group-source designer:<label file> (INFORMATIONAL UPPER BOUND, never a candidate), on 5 boards.')
a = s.index("BOARDS = [")
b = s.index("V34 =")
s = s[:a] + ('BOARDS = ["P8000_WDC_Emulator_P8000_WDC_Emulator", "karabas-nano_karabas-nano-revB",\n'
             '          "nunchuk_rf_hw_NunchukRF_V3", "ThinkerShield_ThinkerShield", "NRC2016_usb_sio"]\n'
             'LABELS = ROOT / "data/grouping/labels"\n') + s[b:]
s = s.replace('ON = ["--bundle-order", "--fr-bundle-first", "--group-source", "same_part"]',
              'ON = ["--bundle-order", "--fr-bundle-first"]')
s = s.replace('str(budget), "0"] + V34 + ON',
              'str(budget), "0"] + V34 + ON + ["--group-source", "designer:" + str(LABELS / (b + ".json"))]')
s = s.replace('default=4', 'default=5')
(r / "router/ldt0_step8_job.py").write_text(s)
