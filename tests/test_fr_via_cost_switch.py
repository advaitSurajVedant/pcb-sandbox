"""tidy-small (pcb-7rus): --fr-via-cost is opt-in; the champion command leaves Freerouting's options untouched."""
from router.fr_keepout import reroute


def test_extra_fr_args_empty_by_default():
    assert reroute.EXTRA_FR_ARGS == []
