"""Potion item definitions."""

import pygame

from src.core.config import asset

from .item import Item


def make_potion_icon(size=32):
    """Draw a crisp pixel-style red healing vial icon."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    # Neutral frame matching other equipment icons
    pygame.draw.rect(surface, (42, 40, 50, 140), (1, 1, size - 2, size - 2), 0, 5)
    pygame.draw.rect(surface, (138, 134, 146, 210), (1, 1, size - 2, size - 2), 2, 5)
    # Cork + neck
    pygame.draw.rect(surface, (164, 118, 72), (13, 6, 6, 3))
    pygame.draw.rect(surface, (186, 206, 224), (12, 9, 8, 5), 1)
    # Bulb flask filled with ruby tonic
    pygame.draw.circle(surface, (214, 52, 68), (16, 20), 7)
    pygame.draw.circle(surface, (245, 250, 255), (16, 20), 7, 1)
    pygame.draw.circle(surface, (255, 168, 178), (13, 18), 2)
    return surface


class DangerousPotion(Item):
    """A volatile potion item placeholder."""

    kind = "Potion"

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["potion"]
        self.stats["description"] = "A bubbling, dangerous-looking potion."
        self.set_image(asset("items", "weapon", "sword.png"))


class HealingPotion(Item):
    """Consumable crimson tonic that restores health when clicked in inventory."""

    kind = "Healing Potion"
    heal_amount = 25

    def __init__(self):
        super().__init__()
        self.stats["categories"] = self.base_categories + ["potion", "consumable"]
        self.stats["description"] = f"Restores +{self.heal_amount} Health when used."
        self.stats["heal_amount"] = self.heal_amount
        if self.cache_key not in self._cache:
            self._cache[self.cache_key] = make_potion_icon()
        self.renderable = self._cache[self.cache_key]

    def consume(self, user):
        """Heal `user` by `heal_amount` and return True when consumed."""
        amount = int(self.stats.get("heal_amount", self.heal_amount))
        if hasattr(user, "change_health"):
            user.change_health(amount)
            return True
        return False
