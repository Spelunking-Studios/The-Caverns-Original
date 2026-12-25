"""Axe weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class Axe(Weapon):
    """Heavy melee axe."""

    kind = "Axe"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.8,
            "damage": 20,
            "crit": 20,
            "_variance": 1,
            "_weight": 25,
        }
        self.stats["categories"] = self.base_categories + ["axe"]
        self.stats["description"] = "Axe"
        self.set_image(asset("items", "weapon", "axe.png"))
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
