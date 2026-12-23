"""Wand ranged weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class Wand(Weapon):
    """Magic-wielding wand that launches Fireball projectiles."""

    kind = "magic"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.8,
            "damage": 20,
            "_variance": 1,
            "ranged": True,
        }
        self.stats["categories"] = self.base_categories + ["wand"]
        self.stats["description"] = "A magic wielding wand"
        self.set_image(asset("items", "weapon", "dagger.png"))
        self.make_description()

    def _player_attack(self, player):
        projectile_cls = player.game.get_prefab("Fireball")
        if projectile_cls:
            projectile_cls(player.game)
