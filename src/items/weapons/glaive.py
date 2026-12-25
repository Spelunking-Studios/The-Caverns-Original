"""Glaive long-reach melee weapon definition."""

from ..icons import make_weapon_icon
from ..weapon import Weapon


class Glaive(Weapon):
    """Polearm weapon with double melee reach and slightly slower swing."""

    kind = "Glaive"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.5,
            "damage": 10,
            "crit": 10,
            "_reach": 2.0,
            "_variance": 2,
            "_weight": 18,
            "_drain": 5,
        }
        self.stats["categories"] = self.base_categories + ["glaive"]
        self.stats["description"] = "A long polearm granting double melee reach."
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_weapon_icon("glaive")
        self.renderable = self._cache[self.cache_key]
        self.make_description()

    def _player_attack(self, player):
        player.attack_state = "attack"
