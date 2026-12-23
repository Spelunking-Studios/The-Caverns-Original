"""Potion item definitions."""

from src.core.config import asset

from .item import Item


class DangerousPotion(Item):
    """A volatile potion item placeholder."""

    kind = "Potion"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["potion"]
        self.stats["description"] = "A bubbling, dangerous-looking potion."
        self.set_image(asset("items", "weapon", "sword.png"))
