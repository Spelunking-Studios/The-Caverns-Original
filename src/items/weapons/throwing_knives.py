"""ThrowingKnives ranged weapon definition."""

from src.core.config import asset

from ..weapon import Weapon


class ThrowingKnives(Weapon):
    """Fast ranged weapon that spawns ThrowingKnife projectiles."""

    kind = "Throwing Knives"

    def __init__(self):
        super().__init__()
        self.stats["attack"] = {
            "cooldown": 0.5,
            "damage": 3,
            "crit": 10,
            "_agile": True,
            "_variance": 1,
            "_ranged": True,
            "_range": True,
        }
        self.stats["categories"] = self.base_categories + ["throwing_knives"]
        self.stats["description"] = "A dangerous set of knives waiting to be tossed"
        self.set_image(asset("items", "weapon", "throwing_knives.png"))
        self.make_description()

    def _player_attack(self, player):
        from src.graphics.fx import WeaponSlashFx

        WeaponSlashFx(player.game, player, self, style="throwing_knives")
        projectile_cls = player.game.get_prefab("ThrowingKnife")
        if projectile_cls:
            projectile_cls(player.game)
