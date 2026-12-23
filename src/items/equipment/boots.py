"""Boots equipment definitions."""

from src.core.config import asset

from ..wearable import Wearable


class Boots(Wearable):
    """Base boots wearable."""

    kind = "Boots"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "boots"]
        self.stats["description"] = "A mysterious pair of Boots"


class BootsSpeed(Boots):
    """Boots granting speed and stamina bonuses."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "A curious pair of army issued boots inscribed with a gold symbol of Lugus"
        )
        self.stats["buffs"] = {
            "speed": 10,
            "stamina_max": 10,
        }
        self.set_image(asset("items", "equipment", "gloves_of_strength.png"))
