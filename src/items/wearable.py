"""Base Wearable equipment class."""

from .item import Item


class Wearable(Item):
    """Base class for equippable passive gear (necklaces, gloves, boots)."""

    base_categories = ["wearable"]
    kind = "Generic Wearable"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = ["wearable"]
        self.stats["rarity"] = self.rarity
        self.stats["equipped"] = False
        self.stats["attack"] = {
            "damage": 1,
            "cooldown": 1,
        }

    def equip(self, *args):
        """Mark the wearable equipped and enable its stat buffs."""
        self.stats["equipped"] = True
        self.stats["buffs_active"] = True

    def unequip(self, *args):
        """Mark the wearable unequipped and disable its stat buffs."""
        self.stats["equipped"] = False
        self.stats["buffs_active"] = False
