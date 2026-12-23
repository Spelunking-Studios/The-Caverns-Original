"""Scaled inventory item icon cache."""

import pygame


class ItemIconCache:
    """Caches item icon surfaces scaled to a uniform inventory slot size."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self._cache = {}

    def get(self, item_id, item):
        """Return a cached icon surface for `item`, or a transparent placeholder."""
        if item_id not in self._cache:
            print(f"\x1b[36mInventoryOverlay: caching renderable for {item_id} item\x1b[0m")
            if item.renderable is not None:
                self._cache[item_id] = pygame.transform.scale(
                    item.renderable,
                    (self.width, self.height),
                )
            else:
                print(
                    "\x1b[93mInventoryOverlay: Warning: no renderable found for the item, "
                    "using a placeholder.\x1b[0m"
                )
                self._cache[item_id] = pygame.Surface(
                    (self.width, self.height),
                    pygame.SRCALPHA,
                ).convert_alpha()
        return self._cache[item_id]

    def clear(self):
        """Drop all cached icon surfaces."""
        self._cache.clear()
