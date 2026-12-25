"""Interactive world pickups (healing fungus and lore notes)."""

import pygame

from src.core.config import asset
from src.graphics import LightSource, Sprite, colors
from src.items import Note
from src.items.gold import make_gold_icon


class Consumable(Sprite):
    """Base interactable world pickup that removes itself once collected."""

    def __init__(self, game, obj_t, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1, game.groups.interactable)
        super().__init__(self.groups)

        self.dump(kwargs, obj_t.properties)
        self.id = obj_t.id
        self.rect = pygame.Rect(obj_t.x, obj_t.y, obj_t.width, obj_t.height)

    def interact(self):
        """Remove the consumable after collection."""
        self.kill()


class Fungus(Consumable):
    """Glowing healing mushroom that restores player health."""

    _image = None

    def __init__(self, game, obj_t, **kwargs):
        if Fungus._image is None:
            Fungus._image = pygame.image.load(asset("objects/fungus.png"))
        super().__init__(game, obj_t, **kwargs)
        self.image = Fungus._image
        self.rect.size = self.image.get_size()
        self.light = LightSource(game, self.rect.copy(), default_size=True)
        self.light.pos = pygame.Vector2(self.rect.center)

    def interact(self):
        """Heal the player by 10 HP."""
        self.game.player.change_health(10)
        super().interact()

    def kill(self):
        """Detach the mushroom's light source when killed."""
        super().kill()
        self.light.kill()


class NoteConsumable(Consumable):
    """Collectible lore note added to the player's inventory."""

    _image = None

    def __init__(self, game, obj_t, **kwargs):
        if NoteConsumable._image is None:
            NoteConsumable._image = pygame.image.load(asset("items/note.png"))
        self.game_id = None
        self.text = ""
        super().__init__(game, obj_t, **kwargs)
        self.image = NoteConsumable._image
        self.rect.size = self.image.get_size()

        if not self.game_id:
            self.game_id = f"{self.game.map.floor.room.get_id()}/{self.id}"
        if self.game_id in self.game.progress["notes_collected"]:
            self.kill()

    def interact(self):
        """Add the note to player inventory and mark it collected."""
        self.game.player.inventory.add_item(Note(self.text))
        self.game.progress["notes_collected"].append(self.game_id)
        super().interact()


class GoldCoin(Sprite):
    """Physical gold pickup dropped by defeated beetles and enemies."""

    _image = None

    def __init__(self, game, obj_t, amount=10, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer1, game.groups.interactable)
        super().__init__(self.groups)

        if GoldCoin._image is None:
            GoldCoin._image = make_gold_icon(14)
        self.amount = int(amount)
        self.dump(kwargs, getattr(obj_t, "properties", {}))
        self.image = GoldCoin._image
        self.pos = pygame.Vector2(obj_t.x, obj_t.y)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.magnet_radius = 150.0
        self.pickup_radius = 22.0
        self.pull_speed = 0.0
        self.max_pull_speed = 520.0
        self.light = LightSource(
            game,
            self.rect.copy(),
            power=0.30,
            radius=38,
            color=colors.wheat_gold,
        )

    def update(self):
        """Pull coin smoothly toward the player when nearby and collect on arrival."""
        player_center = pygame.Vector2(self.game.player.rect.center)
        offset = player_center - self.pos
        dist = offset.length()

        if dist <= self.pickup_radius:
            self.interact()
            return

        if dist <= self.magnet_radius and dist > 0.0:
            dt = max(0.001, min(self.game.dt(), 0.05))
            proximity = 1.0 - (dist / self.magnet_radius)
            target_speed = 110.0 + proximity * (self.max_pull_speed - 110.0)
            self.pull_speed = max(self.pull_speed, target_speed)
            step = min(dist, self.pull_speed * dt)
            self.pos += offset.normalize() * step
            self.rect.center = (int(self.pos.x), int(self.pos.y))
            self.light.pos = self.pos.copy()
        else:
            self.pull_speed = 0.0

    def interact(self):
        """Award the coin's gold (with guild multiplier) and remove the pickup."""
        if hasattr(self.game, "award_gold"):
            self.game.award_gold(self.amount)
        elif getattr(self.game, "character", None) is not None:
            self.game.character.add_gold(self.amount)
        self.kill()

    def kill(self):
        """Detach glow light before removing the coin sprite."""
        if self.light is not None:
            self.light.kill()
        super().kill()
