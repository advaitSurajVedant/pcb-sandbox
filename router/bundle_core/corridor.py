"""Corridor search: A* over the coarse grid of passages, a ribbon needing as many lanes as it has members."""
from router.fr_keepout import corridors


def search(ribbons, grid, conns, pitch):
    return corridors.place_corridors(ribbons, grid, {"pitch": pitch}, conns)
