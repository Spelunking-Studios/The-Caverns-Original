"""Bow aimed ranged weapon definition."""

from ..icons import make_weapon_icon
from ..weapon import Weapon


class Bow(Weapon):
    """Aimed ranged bow: hold to draw (slower movement), release to fire."""

    kind = "Bow"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.8,
            "damage": 7,
            "crit": 10,
            "_aimed": True,
            "_no_strength": True,
            "_ranged": True,
            "_range": True,
            "_variance": 1,
            "_drain": 3,
        }
        self.stats["categories"] = self.base_categories + ["bow"]
        self.stats["description"] = (
            "A supple wooden bow. Hold to draw and slow your step; release to loose an arrow."
        )
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_weapon_icon("bow")
        self.renderable = self._cache[self.cache_key]
        self.make_description()

    def _player_attack(self, player):
        arrow_cls = player.game.get_prefab("Arrow")
        if arrow_cls:
            arrow_cls(player.game)
