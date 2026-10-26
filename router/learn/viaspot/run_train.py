import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))

from router.learn.viaspot.train import main  # noqa: E402

main()
