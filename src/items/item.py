"""Base Item class with lazy surface caching and JSON deserialization."""

import uuid
from time import time

import pygame


class Item:
    """Base class for all weapons, wearables, consumables, and notes."""

    _cache = {}
    base_categories = []
    kind = "Generic Item"

    def __init__(self):
        self.id = str(uuid.uuid4())
        self.cache_key = f"renderable__{self.__class__.__name__}"
        self.stats = {
            "categories": [],
            "description": "Base item",
            "use": {
                "fn": self.action,
                "last": -1,
            },
            "buffs_active": False,
            "buffs": {},
        }
        self.renderable = None

    def action(self, user):
        """Invoke `_attack` if the item has an attack definition past cooldown."""
        current_time = time()
        if (
            "attack" in self.stats
            and self.stats["attack"].get("cooldown", 0)
            < current_time - self.stats["use"].get("last", -1)
        ):
            self._attack(user)
            self.stats["use"]["last"] = current_time

    def set_image(self, path):
        """Load and cache the item's icon surface by class cache key."""
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = pygame.image.load(path).convert_alpha()
        self.renderable = self._cache.get(self.cache_key)

    def deserialize(self, data):
        """Restore item stats and identifier from serialized JSON data."""
        self.stats = dict(data)
        self.id = self.stats.pop("id")
        self.stats.pop("class", None)
        self.stats["use"] = {
            "fn": self.action,
            "last": -1,
        }

    def _attack(self, user):
        print(
            "\x1b[93mWARNING: Base item was used, but it doesn't do anything.\x1b[0m"
        )

    def get_categories(self):
        """Return the category tags assigned to this item."""
        return self.stats["categories"]

    def format_stat_lines(self):
        """Return human-readable stat buff / shield property lines for UI display."""
        buff_labels = {
            "health_max": "Max Health",
            "stamina_max": "Max Stamina",
            "hearth_max": "Max Hearth",
            "strength": "Strength",
            "speed": "Speed",
            "defense": "Defense",
            "crit": "Crit Chance %",
            "attack_variance": "Damage Variance",
            "vision_bonus": "Light Radius",
            "condition_resistance": "Condition Resist %",
            "poison_resistance": "Poison Resist %",
            "poison_immune": "Poison Immunity",
            "move_slow_resistance": "Slow Resist %",
            "move_slow_immune": "Slow Immunity",
        }
        lines = []
        for key, value in self.stats.get("buffs", {}).items():
            label = buff_labels.get(key, key.replace("_", " ").title())
            if key.endswith("_immune") and value:
                lines.append(label)
            elif value > 0:
                lines.append(f"+{value} {label}")
            elif value < 0:
                lines.append(f"{value} {label}")

        props = self.stats.get("properties", {})
        if "defense" in props:
            lines.append(f"Block Defense: {props['defense']}")
        if "drain_per_sec" in props:
            lines.append(f"Hold Drain: {props['drain_per_sec']}/s")
        if "hit_drain" in props:
            lines.append(f"Block Shock: {props['hit_drain']} stam")
        return lines

    def get_display_description(self):
        """Return description paired with clearly formatted stat lines."""
        base = self.stats.get("description", "")
        stat_lines = self.format_stat_lines()
        if not stat_lines:
            return base
        return f"{base}\n" + "\n".join(stat_lines) if base else "\n".join(stat_lines)
