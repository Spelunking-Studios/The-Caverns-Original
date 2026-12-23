"""World spawning helpers."""

import random


def get_random_zone_position(game):
    """Return a random (x, y) position weighted by zone area."""
    zones = game.groups.zones.sprites()
    weights = [zone.rect.w * zone.rect.h for zone in zones]
    selected_zone = random.choices(zones, weights=weights, k=1)[0]
    return selected_zone.random_position()
