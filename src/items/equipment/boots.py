"""Boots equipment definitions."""

from src.core.config import asset

from ..icons import make_rarity_icon
from ..wearable import Wearable


_BOOTS_ICON = asset("items", "equipment", "boots.png")


class Boots(Wearable):
    """Base boots wearable."""

    kind = "Boots"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "boots"]
        self.stats["description"] = "A mysterious pair of Boots"

    def _apply_rarity_icon(self):
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_rarity_icon(_BOOTS_ICON)
        self.renderable = self._cache[self.cache_key]


class BootsSpeed(Boots):
    """Legacy boots granting speed and stamina bonuses."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "A curious pair of army issued boots inscribed with a gold symbol of Lugus"
        )
        self.stats["buffs"] = {
            "speed": 4,
            "stamina_max": 10,
        }
        self._apply_rarity_icon()


# --- Common Boots ---


class BootsOfSpeed(Boots):
    """Common boots increasing movement speed."""

    kind = "Boots of Speed"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases movement speed (+3)."
        self.stats["buffs"] = {"speed": 3}
        self._apply_rarity_icon()


class SturdyBoots(Boots):
    """Common boots increasing defense."""

    kind = "Sturdy Boots"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases defense (+2)."
        self.stats["buffs"] = {"defense": 2}
        self._apply_rarity_icon()


class BootsOfPersistence(Boots):
    """Common boots lessening movement-limiting conditions."""

    kind = "Boots of Persistence"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Lessens movement-limiting conditions (+35% resistance)."
        self.stats["buffs"] = {"move_slow_resistance": 35}
        self._apply_rarity_icon()


# --- Rare Boots ---


class AgileBoots(Boots):
    """Rare boots greatly increasing movement speed."""

    kind = "Agile Boots"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases movement speed (+6)."
        self.stats["buffs"] = {"speed": 6}
        self._apply_rarity_icon()


class ReinforcedBoots(Boots):
    """Rare boots providing stronger defense."""

    kind = "Reinforced Boots"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases defense (+5)."
        self.stats["buffs"] = {"defense": 5}
        self._apply_rarity_icon()


class BootsOfMobility(Boots):
    """Rare boots granting immunity to movement-limiting conditions."""

    kind = "Boots of Mobility"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Grants immunity to movement-limiting conditions."
        self.stats["buffs"] = {"move_slow_immune": 1, "move_slow_resistance": 100}
        self._apply_rarity_icon()


# --- Mystic Boots ---


class AdventurerBoots(Boots):
    """Mystic well-rounded boots granting speed and defense."""

    kind = "Adventurer Boots"
    rarity = "mystic"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "The staple of any true adventurer. Increases speed (+5) and defense (+4)."
        )
        self.stats["buffs"] = {"speed": 5, "defense": 4}
        self._apply_rarity_icon()


# --- Legendary Boots ---


class SwiftstepSandals(Boots):
    """Legendary winged sandals granting huge speed and slow immunity."""

    kind = "Swiftstep Sandals"
    rarity = "legendary"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "Winged sandals letting you skim above the stone. Greatly increases speed (+9) "
            "and grants immunity to movement-limiting conditions."
        )
        self.stats["buffs"] = {
            "speed": 9,
            "move_slow_immune": 1,
            "move_slow_resistance": 100,
        }
        self._apply_rarity_icon()


ALL_BOOTS = [
    "BootsSpeed",
    "BootsOfSpeed",
    "SturdyBoots",
    "BootsOfPersistence",
    "AgileBoots",
    "ReinforcedBoots",
    "BootsOfMobility",
    "AdventurerBoots",
    "SwiftstepSandals",
]
