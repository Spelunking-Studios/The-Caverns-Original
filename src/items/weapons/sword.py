"""Sword weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class Sword(Weapon):
    """Balanced melee sword."""

    kind = "Sword"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.4,
            "damage": 10,
            "crit": 10,
            "_variance": 2,
            "_weight": 10,
        }
        self.stats["categories"] = self.base_categories + ["sword"]
        self.stats["description"] = "A well balanced sword inscribed with the name Cormac"
        self.set_image(asset("items", "weapon", "sword.png"))
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
