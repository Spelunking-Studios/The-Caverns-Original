"""Gloves equipment definitions."""

from src.core.config import asset

from ..wearable import Wearable


class Gloves(Wearable):
    """Base gloves wearable."""

    kind = "Gloves"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "gloves"]
        self.stats["description"] = "A mysterious pair of gloves"


class GlovesStrength(Gloves):
    """Leather gloves granting strength, stamina, and health bonuses."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "A hefty pair of old leather gloves. You feel stronger wearing them."
        )
        self.stats["buffs"] = {
            "strength": 10,
            "stamina_max": 20,
            "health_max": 10,
        }
        self.set_image(asset("items", "equipment", "gloves_of_strength.png"))
