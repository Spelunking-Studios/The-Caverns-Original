"""Interactive loot chest world object."""

import pygame
import pymunk

from src import items
from src.core.config import asset, now
from src.core.physics import CollisionType
from src.graphics.sprite import Sprite


class Chest(Sprite):
    """Static world chest that grants its configured item on first interaction."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = [
            game.sprites,
            game.layer1,
            game.groups.colliders,
            game.groups.interactable,
        ]
        super().__init__(self.groups)

        self.id = obj_t.id
        self.game_id = None
        self.argument = None
        self.item = None
        self.dump(kwargs, obj_t.properties)

        self.obj_t = obj_t
        self.rect = pygame.Rect(obj_t.x, obj_t.y, 64, 64)
        self.image = pygame.image.load(asset("objects", "Chest.png"))
        self.last_interact = 0
        self.item = getattr(items, self.item) if isinstance(self.item, str) else self.item

        self.opened = False
        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.body.position = (obj_t.x + 32, obj_t.y + 32)
        self.shape = pymunk.Poly.create_box(self.body, (64, 64))
        self.shape.collision_type = CollisionType.WALL
        self.shape.friction = 0.5
        self.game.space.add(self.body, self.shape)

        if not self.game_id:
            self.game_id = f"{self.game.map.floor.room.get_id()}/{self.id}"
        if self.game_id in game.progress["chests_opened"]:
            self.opened = True

    def update(self):
        """Chests are static until interacted with."""

    def interact(self):
        """Open the chest and award its contained item, or report empty."""
        if now() - self.last_interact <= 900:
            return

        if self.opened:
            self.game.dialogue_screen.dialogue_from_text("The chest is empty. . .")
        elif self.item is not None:
            name = self.item.kind
            self.game.dialogue_screen.dialogue_from_text(f"You find a {name}")
            new_item = self.item(self.argument) if self.argument else self.item()
            self.game.player.inventory.add_item(new_item)
            self.game.progress["chests_opened"].append(self.game_id)
            self.opened = True
            self.game.toggle_inventory()

        self.last_interact = now()
