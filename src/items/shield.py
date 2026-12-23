"""Shield item definition."""

from src.core.config import asset

from .item import Item


class Shield(Item):
    """Equippable off-hand shield that blocks enemy projectiles."""

    kind = "Shield"

    def __init__(self):
        super().__init__()
        self.stats["properties"] = {
            "defense": 2,
            "_weight": 25,
        }
        self.stats["buffs"] = {
            "speed": -30,
        }
        self.stats["categories"] = self.base_categories + ["shield"]
        self.stats["description"] = "A sturdy shield"
        self.set_image(asset("items", "weapon", "shield.png"))

    def action(self, user):
        """Raise the user's shield and activate its speed penalty buff."""
        super().action(user)
        user.shield.activate()
        self.stats["buffs_active"] = True

    def unaction(self, user):
        """Lower the user's shield and deactivate its buff."""
        user.shield.deactivate()
        self.stats["buffs_active"] = False
