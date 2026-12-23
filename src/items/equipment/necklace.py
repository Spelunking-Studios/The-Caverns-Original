"""Necklace equipment definitions."""

from src.core.config import asset

from ..wearable import Wearable


class Necklace(Wearable):
    """Base necklace wearable."""

    kind = "Necklace"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "necklace"]
        self.stats["description"] = "A mysterious Necklace"


class NecklaceAlerting(Necklace):
    """Necklace that increases max health and activates the bat alert HUD."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = "An old bronze Necklace with an engraving of a bat on it"
        self.stats["buffs"] = {"health_max": 10}
        self.set_image(asset("items", "equipment", "necklace_of_alerting.png"))

    def equip(self, game):
        """Activate the bat alert HUD and enable buffs."""
        game.alert_hud.activate()
        super().equip()

    def unequip(self, game):
        """Deactivate the bat alert HUD and disable buffs."""
        game.alert_hud.deactivate()
        super().unequip()
