"""Mace weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class Mace(Weapon):
    """Spiked bludgeoning melee weapon with bonus crit chance."""

    kind = "Mace"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.4,
            "damage": 8,
            "crit": 25,
            "_defense_piercing": 2,
            "_variance": 4,
            "_weight": 25,
        }
        self.stats["categories"] = self.base_categories + ["mace"]
        self.stats["description"] = (
            "A very heavy mace. The spiked head has begun to rust "
            "from the blood of countless victims"
        )
        self.set_image(asset("items", "weapon", "mace.png"))
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
