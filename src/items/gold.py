"""Gold currency item definition."""

import pygame

from src.graphics import colors

from .item import Item


def make_gold_icon(size=32):
    """Draw a simple glowing golden coin surface."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center = (size // 2, size // 2)
    outer_r = max(4, size // 2 - 2)
    inner_r = max(2, outer_r - 3)
    pygame.draw.circle(surface, colors.amber, center, outer_r)
    pygame.draw.circle(surface, colors.wheat_gold, center, inner_r)
    pygame.draw.circle(surface, colors.yellow, (center[0] - 2, center[1] - 2), max(1, inner_r // 3))
    return surface


class Gold(Item):
    """Currency item representing cavern gold coins."""

    kind = "Gold"

    def __init__(self, amount=10):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["gold", "currency"]
        self.stats["amount"] = int(amount)
        self.stats["description"] = f"{int(amount)} gold coins salvaged from the caverns."
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_gold_icon(48)
        self.renderable = self._cache[self.cache_key]

    @property
    def amount(self):
        """Return the gold coin amount stored in this item."""
        return int(self.stats.get("amount", 0))
