"""Gloves and bracer equipment definitions."""

from src.core.config import asset

from ..icons import make_rarity_icon
from ..wearable import Wearable

_GLOVES_ICON = asset("items", "equipment", "gloves_of_strength.png")


class Gloves(Wearable):
    """Base gloves/bracers wearable."""

    kind = "Gloves"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["wearable", "gloves"]
        self.stats["description"] = "A mysterious pair of gloves"

    def _apply_rarity_icon(self):
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_rarity_icon(_GLOVES_ICON, self.rarity)
        self.renderable = self._cache[self.cache_key]


class GlovesStrength(Gloves):
    """Legacy leather gloves granting strength, stamina, and health bonuses."""

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "A hefty pair of old leather gloves. You feel stronger wearing them."
        )
        self.stats["buffs"] = {
            "strength": 10,
            "stamina_max": 20,
            "health_max": 10,
        }
        self.set_image(_GLOVES_ICON)


# --- Common Bracers ---


class GlovesOfDefense(Gloves):
    """Common gloves increasing defense."""

    kind = "Gloves of Defense"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases defense (+2)."
        self.stats["buffs"] = {"defense": 2}
        self._apply_rarity_icon()


class GlovesOfStrength(Gloves):
    """Common gloves increasing strength."""

    kind = "Gloves of Strength"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases strength (+5)."
        self.stats["buffs"] = {"strength": 5}
        self._apply_rarity_icon()


class GlovesOfFerocity(Gloves):
    """Common gloves increasing critical strike chance."""

    kind = "Gloves of Ferocity"
    rarity = "common"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Increases critical chance (+5%)."
        self.stats["buffs"] = {"crit": 5}
        self._apply_rarity_icon()


# --- Rare Bracers ---


class BracersOfStone(Gloves):
    """Rare bracers greatly increasing defense."""

    kind = "Bracers of Stone"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases defense (+5)."
        self.stats["buffs"] = {"defense": 5}
        self._apply_rarity_icon()


class BracersOfTheGiants(Gloves):
    """Rare bracers greatly increasing strength."""

    kind = "Bracers of the Giants"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases strength (+12)."
        self.stats["buffs"] = {"strength": 12}
        self._apply_rarity_icon()


class BracersOfSavagery(Gloves):
    """Rare bracers greatly increasing critical strike chance."""

    kind = "Bracers of Savagery"
    rarity = "rare"

    def __init__(self):
        super().__init__()
        self.stats["description"] = "Greatly increases critical chance (+12%)."
        self.stats["buffs"] = {"crit": 12}
        self._apply_rarity_icon()


# --- Mystic Bracers ---


class GamblersGauntlet(Gloves):
    """Mystic gauntlets raising crit, strength, and damage variance wildly."""

    kind = "Gambler's Gauntlet"
    rarity = "mystic"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "Imbued with a reckless spellcaster's charm. Increases crit (+10%), "
            "strength (+6), and wildly boosts damage variance (+6)."
        )
        self.stats["buffs"] = {"crit": 10, "strength": 6, "attack_variance": 6}
        self._apply_rarity_icon()


# --- Legendary Bracers ---


class DraconicVambrace(Gloves):
    """Legendary scaly vambrace greatly boosting strength, defense, and crit."""

    kind = "Draconic Vambrace"
    rarity = "legendary"

    def __init__(self):
        super().__init__()
        self.stats["description"] = (
            "Imbues you with draconic power. Greatly increases strength (+18) "
            "and defense (+8), and increases crit chance (+10%)."
        )
        self.stats["buffs"] = {"strength": 18, "defense": 8, "crit": 10}
        self._apply_rarity_icon()


ALL_GLOVES = [
    "GlovesStrength",
    "GlovesOfDefense",
    "GlovesOfStrength",
    "GlovesOfFerocity",
    "BracersOfStone",
    "BracersOfTheGiants",
    "BracersOfSavagery",
    "GamblersGauntlet",
    "DraconicVambrace",
]
