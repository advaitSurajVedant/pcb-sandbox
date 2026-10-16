"""pcb-vxz9 (placement-v13): crossing counter and the switch's default."""
import inspect
import sys
from pathlib import Path

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import group_lineup as gl
from router.place import placer  # noqa: E402


def test_cross_counts_and_shared_endpoint():
    A = np.array([[0, 0, 2, 2]], float)
    B = np.array([[0, 2, 2, 0], [0, 0, 2, 0]], float)  # first crosses, second shares an endpoint
    assert gl._cross(A, B) == 1
    assert gl._self(np.vstack([A, B[:1]])) == 1


def test_switch_defaults_off():
    assert inspect.signature(placer.place).parameters["group_lineup"].default is False
