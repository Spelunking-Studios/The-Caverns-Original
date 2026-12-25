"""Shield item definitions covering all 5 types across Wooden, Iron, and Magic tiers."""

from src.core.config import asset

from .icons import make_shield_icon
from .item import Item


class Shield(Item):
    """Equippable off-hand shield that blocks enemy projectiles."""

    kind = "Shield"
    shield_type = "targe"
    material = "wooden"
    base_defense = 2
    weight = 25
    speed_penalty = -30
    drain_per_sec = 2.0
    hit_drain = 20
    dmg_drain = 1.0
    cover_arc = 1.0
    description = "A sturdy shield."
    use_procedural_icon = False

    def __init__(self):
        super().__init__()
        self.stats["properties"] = {
            "defense": self.base_defense,
            "_weight": self.weight,
            "drain_per_sec": self.drain_per_sec,
            "hit_drain": self.hit_drain,
            "dmg_drain": self.dmg_drain,
            "cover_arc": self.cover_arc,
            "shield_type": self.shield_type,
            "material": self.material,
        }
        self.stats["buffs"] = {
            "speed": self.speed_penalty,
        }
        self.stats["categories"] = self.base_categories + ["shield"]
        self.stats["description"] = self.description
        if self.use_procedural_icon:
            if self.cache_key not in self._cache:
                self._cache[self.cache_key] = make_shield_icon(self.shield_type, self.material)
            self.renderable = self._cache[self.cache_key]
        else:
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


# Ordered lightest -> heaviest per design spec (Shields tab).
_SHIELD_TYPES = {
    "buckler": {
        "label": "Buckler",
        "defense": 1,
        "weight": 10,
        "speed_penalty": -10,
        "cover_arc": 0.65,
        "desc": "A light small circle shield; easy to maneuver with narrower cover.",
    },
    "targe": {
        "label": "Targe",
        "defense": 2,
        "weight": 20,
        "speed_penalty": -20,
        "cover_arc": 1.0,
        "desc": "A balanced round shield serving as the baseline for defense and mobility.",
    },
    "heater": {
        "label": "Heater",
        "defense": 3,
        "weight": 18,
        "speed_penalty": -18,
        "cover_arc": 1.1,
        "desc": "A triangular shield offering strong protection while staying nimble.",
    },
    "kite": {
        "label": "Kite",
        "defense": 4,
        "weight": 30,
        "speed_penalty": -30,
        "cover_arc": 1.3,
        "desc": "A long teardrop shield granting wide cover at the cost of agility.",
    },
    "scutum": {
        "label": "Scutum",
        "defense": 5,
        "weight": 40,
        "speed_penalty": -40,
        "cover_arc": 1.5,
        "desc": "A tall rounded rectangular shield with unmatched cover and heavy heft.",
    },
}

_MATERIAL_TIERS = {
    "wooden": {
        "label": "Wooden",
        "defense_bonus": 0,
        "drain_per_sec": 2.0,
        "hit_drain": 20,
        "dmg_drain": 1.0,
        "note": "Basic wooden construction.",
    },
    "iron": {
        "label": "Iron",
        "defense_bonus": 2,
        "drain_per_sec": 3.5,
        "hit_drain": 14,
        "dmg_drain": 0.7,
        "note": "Lower stamina hit on blocks, heavier drain while raised.",
    },
    "magic": {
        "label": "Magic",
        "defense_bonus": 4,
        "drain_per_sec": 2.5,
        "hit_drain": 11,
        "dmg_drain": 0.5,
        "note": "Enchanted ward reinforcing blocks with minimal stamina shock.",
    },
}


def _make_shield_class(material_key, type_key):
    mat = _MATERIAL_TIERS[material_key]
    spec = _SHIELD_TYPES[type_key]
    cls_name = f"{mat['label']}{spec['label']}"
    return type(
        cls_name,
        (Shield,),
        {
            "__module__": __name__,
            "__doc__": f"{mat['label']} {spec['label']} shield variant.",
            "kind": f"{mat['label']} {spec['label']}",
            "shield_type": type_key,
            "material": material_key,
            "base_defense": spec["defense"] + mat["defense_bonus"],
            "weight": spec["weight"],
            "speed_penalty": spec["speed_penalty"],
            "drain_per_sec": mat["drain_per_sec"],
            "hit_drain": mat["hit_drain"],
            "dmg_drain": mat["dmg_drain"],
            "cover_arc": spec["cover_arc"],
            "description": f"{spec['desc']} {mat['note']}",
            "use_procedural_icon": True,
        },
    )


WoodenBuckler = _make_shield_class("wooden", "buckler")
IronBuckler = _make_shield_class("iron", "buckler")
MagicBuckler = _make_shield_class("magic", "buckler")

WoodenTarge = _make_shield_class("wooden", "targe")
IronTarge = _make_shield_class("iron", "targe")
MagicTarge = _make_shield_class("magic", "targe")

WoodenHeater = _make_shield_class("wooden", "heater")
IronHeater = _make_shield_class("iron", "heater")
MagicHeater = _make_shield_class("magic", "heater")

WoodenKite = _make_shield_class("wooden", "kite")
IronKite = _make_shield_class("iron", "kite")
MagicKite = _make_shield_class("magic", "kite")

WoodenScutum = _make_shield_class("wooden", "scutum")
IronScutum = _make_shield_class("iron", "scutum")
MagicScutum = _make_shield_class("magic", "scutum")

ALL_SHIELDS = [
    "Shield",
    "WoodenBuckler",
    "IronBuckler",
    "MagicBuckler",
    "WoodenTarge",
    "IronTarge",
    "MagicTarge",
    "WoodenHeater",
    "IronHeater",
    "MagicHeater",
    "WoodenKite",
    "IronKite",
    "MagicKite",
    "WoodenScutum",
    "IronScutum",
    "MagicScutum",
]
