"""Base Weapon class."""

from random import randint

from .item import Item


class Weapon(Item):
    """Base class for melee and ranged weapons."""

    base_categories = ["weapon"]
    kind = "Generic Weapon"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = ["weapon"]
        self.stats["attack"] = {
            "damage": 1,
            "cooldown": 1,
        }

    def make_description(self):
        """Expose public attack stats as attributes and append them to description."""
        for key, value in self.stats["attack"].items():
            setattr(self, key, value)

        public_stats = [
            f"{key}: {value}"
            for key, value in self.stats["attack"].items()
            if not key.startswith("_")
        ]
        if public_stats:
            self.stats["description"] += "\n\n" + "\n".join(public_stats)

    def _route_attack(self, user):
        if user.__class__.__name__ == "Player" and hasattr(self, "_player_attack"):
            self._player_attack(user)
        else:
            self._base_attack(user)

    def _base_attack(self, user):
        print(
            f"\x1b[93mWARNING: Base attack for {self.__class__.__name__} "
            f"was used by {user.__class__.__name__}, but it doesn't do anything.\x1b[0m"
        )

    def _attack(self, user):
        self._route_attack(user)

    def get_attack_damage(self, user):
        """Return a (damage, is_crit) tuple for this weapon."""
        return self.stats["attack"]["damage"], randint(0, 5) == 0

    def get_drain(self):
        """Return the stamina cost per attack."""
        return self.stats["attack"].get("_drain", 4)
