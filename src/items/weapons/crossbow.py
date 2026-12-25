"""Crossbow pre-loaded aimed ranged weapon definition."""

from ..icons import make_weapon_icon
from ..weapon import Weapon


class Crossbow(Weapon):
    """Ranged crossbow that clicks once to load, then fires on the next release."""

    kind = "Crossbow"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 1.0,
            "damage": 5,
            "crit": 10,
            "_aimed": True,
            "_loaded": True,
            "_no_strength": True,
            "_ranged": True,
            "_range": True,
            "_variance": 1,
            "_drain": 3,
        }
        self.stats["categories"] = self.base_categories + ["crossbow"]
        self.stats["description"] = (
            "A heavy crossbow. Click once to load a bolt, then aim and release to fire."
        )
        self.loaded = False
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_weapon_icon("crossbow")
        self.renderable = self._cache[self.cache_key]
        self.make_description()

    def _player_attack(self, player):
        if not self.loaded:
            self.loaded = True
            return
        self.loaded = False
        arrow_cls = player.game.get_prefab("Arrow")
        if arrow_cls:
            arrow_cls(player.game)
