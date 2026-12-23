"""GreatSword weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class GreatSword(Weapon):
    """Slow, extremely high-damage melee sword."""

    kind = "Great Sword"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 8,
            "damage": 210,
            "_variance": 1,
            "_weight": 920,
        }
        self.stats["categories"] = self.base_categories + ["sword"]
        self.stats["description"] = "Great sword"
        self.set_image(asset("items", "weapon", "sword.png"))
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
