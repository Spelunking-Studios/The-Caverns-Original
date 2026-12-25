"""Necklace and amulet equipment definitions."""

from src.core.config import asset

from ..icons import make_rarity_icon
from ..wearable import Wearable

_NECKLACE_ICON = asset("items", "equipment", "necklace_of_alerting.png")


class Necklace(Wearable):
    """Base necklace wearable."""

    kind = "Necklace"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "necklace"]
        self.stats["description"] = "A mysterious Necklace"

    def _apply_rarity_icon(self):
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_rarity_icon(_NECKLACE_ICON, self.rarity)
        self.renderable = self._cache[self.cache_key]


class NecklaceAlerting(Necklace):
    """Necklace that increases max health and activates the bat alert HUD."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = "An old bronze Necklace with an engraving of a bat on it"
        self.stats["buffs"] = {"health_max": 10}
        self.set_image(_NECKLACE_ICON)

    def equip(self, game):
        """Activate the bat alert HUD and enable buffs."""
        game.alert_hud.activate()
        super().equip()

    def unequip(self, game):
        """Deactivate the bat alert HUD and disable buffs."""
        game.alert_hud.deactivate()
        super().unequip()


# --- Common Amulets ---


class NecklaceOfHealth(Necklace):
    """Common amulet increasing maximum health."""

    kind = "Necklace of Health"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases max health (+10)."
        self.stats["buffs"] = {"health_max": 10}
        self._apply_rarity_icon()


class NecklaceOfChance(Necklace):
    """Common amulet increasing critical strike chance."""

    kind = "Necklace of Chance"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases critical chance (+5%)."
        self.stats["buffs"] = {"crit": 5}
        self._apply_rarity_icon()


class NecklaceOfResistance(Necklace):
    """Common amulet lessening the impact of negative conditions."""

    kind = "Necklace of Resistance"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Lessens impacts of negative conditions (+25% resistance)."
        self.stats["buffs"] = {"condition_resistance": 25}
        self._apply_rarity_icon()


# --- Rare Amulets ---


class AmuletOfLife(Necklace):
    """Rare amulet greatly increasing maximum health."""

    kind = "Amulet of Life"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases max health (+25)."
        self.stats["buffs"] = {"health_max": 25}
        self._apply_rarity_icon()


class AmuletOfTheOdds(Necklace):
    """Rare amulet greatly increasing critical strike chance."""

    kind = "Amulet of the Odds"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases critical chance (+12%)."
        self.stats["buffs"] = {"crit": 12}
        self._apply_rarity_icon()


class AmuletOfPurity(Necklace):
    """Rare amulet granting immunity to poison."""

    kind = "Amulet of Purity"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Grants immunity to poison."
        self.stats["buffs"] = {"poison_immune": 1, "poison_resistance": 100}
        self._apply_rarity_icon()


# --- Mystic Amulet ---


class TalismanOfProtection(Necklace):
    """Mystic amulet boosting health and granting a soft glowing vision aura."""

    kind = "Talisman of Protection"
    rarity = "mystic"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "An enchanted gem filling you with calm. Increases max health (+20) "
            "and grants a glowing aura (+70 vision)."
        )
        self.stats["buffs"] = {"health_max": 20, "vision_bonus": 70}
        self._apply_rarity_icon()


# --- Legendary Amulet ---


class ThuribleOfTerra(Necklace):
    """Legendary amulet housing enchanted magma for strong vision and health."""

    kind = "Thurible of Terra"
    rarity = "legendary"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "Contains a drop of enchanted magma carrying the spirit of Mother Earth. "
            "Grants a radiant glow (+160 vision) and greatly increases max health (+45)."
        )
        self.stats["buffs"] = {"health_max": 45, "vision_bonus": 160}
        self._apply_rarity_icon()


ALL_NECKLACES = [
    "NecklaceAlerting",
    "NecklaceOfHealth",
    "NecklaceOfChance",
    "NecklaceOfResistance",
    "AmuletOfLife",
    "AmuletOfTheOdds",
    "AmuletOfPurity",
    "TalismanOfProtection",
    "ThuribleOfTerra",
]
