"""Base Item class with lazy surface caching and JSON deserialization."""

import uuid
from time import time

import pygame


class Item:
    """Base class for all weapons, wearables, consumables, and notes."""

    _cache = {}
    base_categories = []
    kind = "Generic Item"

    def __init__(self):
        self.id = str(uuid.uuid4())
        self.cache_key = f"renderable__{self.__class__.__name__}"
        self.stats = {
            "categories": [],
            "description": "Base item",
            "use": {
                "fn": self.action,
                "last": -1,
            },
            "buffs_active": False,
            "buffs": {},
        }
        self.renderable = None

    def action(self, user):
        """Invoke `_attack` if the item has an attack definition past cooldown."""
        current_time = time()
        if (
            "attack" in self.stats
            and self.stats["attack"].get("cooldown", 0)
            < current_time - self.stats["use"].get("last", -1)
        ):
            self._attack(user)
            self.stats["use"]["last"] = current_time

    def set_image(self, path):
        """Load and cache the item's icon surface by class cache key."""
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = pygame.image.load(path).convert_alpha()
        self.renderable = self._cache.get(self.cache_key)

    def deserialize(self, data):
        """Restore item stats and identifier from serialized JSON data."""
        self.stats = dict(data)
        self.id = self.stats.pop("id")
        self.stats.pop("class", None)
        self.stats["use"] = {
            "fn": self.action,
            "last": -1,
        }

    def _attack(self, user):
        print(
            "\x1b[93mWARNING: Base item was used, but it doesn't do anything.\x1b[0m"
        )

    def get_categories(self):
        """Return the category tags assigned to this item."""
        return self.stats["categories"]
