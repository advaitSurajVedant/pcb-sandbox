import importlib.util, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("t", R / "scripts/e465_s7_tab.py")
