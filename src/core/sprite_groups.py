"""Centralized sprite group management."""

import pygame
from pygame.sprite import Group


class Grouper:
    """Manages categorized sprite groups and proximity queries."""

    def __init__(self):
        self.players = Group()
        self.enemies = Group()
        self.bats = Group()
        self.light_sources = Group()
        self.colliders = Group()
        self.interactable = Group()
        self.p_projectiles = Group()
        self.e_projectiles = Group()
        self.particle_emitters = Group()
        self.zones = Group()

    def get_proximity_sprites(self, sprite, proximity=300, groups=None):
        """Return sprites within `proximity` pixels of `sprite`."""
        if groups is None:
            return []

        target_groups = groups if isinstance(groups, list) else [groups]
        sprite_center = pygame.Vector2(sprite.rect.center)
        nearby = []

        for group in target_groups:
            for entity in group:
                entity_center = pygame.Vector2(entity.rect.center)
                if entity_center.distance_to(sprite_center) <= proximity:
                    nearby.append(entity)

        return nearby

    def clear_all(self):
        """Empty every managed group without killing sprites."""
        for group in self.all_groups():
            group.empty()

    def kill_all(self, preserve=None):
        """Kill every sprite across all groups except those in `preserve`."""
        protected = set(preserve) if preserve else set()
        for group in self.all_groups():
            for sprite in list(group):
                if sprite not in protected:
                    sprite.kill()

    def all_groups(self):
        """Return a list of all Group instances managed by this Grouper."""
        return [value for value in self.__dict__.values() if isinstance(value, Group)]
