"""Dagger weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class Dagger(Weapon):
    """Fast starter melee dagger."""

    kind = "Dagger"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.2,
            "damage": 5,
            "crit": 10,
            "_agile": True,
            "_variance": 1,
            "_weight": 10,
            "_drain": 4,
        }
        self.stats["categories"] = self.base_categories + ["dagger"]
        self.stats["description"] = "Base dagger"
        self.set_image(asset("items", "weapon", "dagger.png"))
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
