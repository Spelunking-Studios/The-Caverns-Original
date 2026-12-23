"""Tiled map loading and floor/room transition management."""

import os

import pygame
import pytmx

from src.core import config
from src.core.config import tiled_asset
from src.entities import enemies
from src.world import objects as world_objects


class GameMap:
    """Manages dungeon floors and switching rooms across floors."""

    def __init__(self, game, index=0):
        self.game = game
        self.floors = [Floor(game, "Floor1")]
        self.index = index
        self.floor = self.floors[self.index]

    def load_floor(self, num=None, room_name=None):
        """Select a floor by index (or current index) and load a room."""
        target_index = self.index if num is None else num
        self.floor = self.floors[target_index]
        self.floor.load(room_name=room_name)

    def load_procedural_cavern(self, depth=1, seed=None):
        """Generate and activate a single continuous cellular automata cavern."""
        from src.world.procedural import ProceduralRoom

        self.floor = self.floors[0]
        self.floor.room = ProceduralRoom(self.floor, depth=depth, seed=seed)
        self.floor.room.load()

    def switch_room(self, room_name, start_obj="Entrance"):
        """Clear current room sprites (preserving player sprites) and enter `room_name`."""
        for sprite in list(self.floor.room.sprites):
            sprite.kill()

        self.game.groups.kill_all(self.game.player.get_sprites())
        self.floor.enter_room(room_name, start_obj)

    def get_room(self):
        """Return the currently loaded Room instance."""
        return self.floor.room

    def next_floor(self):
        """Advance to the next floor and load it."""
        self.index += 1
        self.load_floor()


class Floor:
    """Represents a dungeon floor backed by a folder of Tiled `.tmx` room files."""

    def __init__(self, game, folder="Floor1"):
        self.game = game
        self.name = folder
        self.folder_path = tiled_asset(folder)
        self.room_paths = sorted(
            os.path.join(self.folder_path, entry)
            for entry in os.listdir(self.folder_path)
            if entry.endswith(".tmx") and os.path.isfile(os.path.join(self.folder_path, entry))
        )
        self.rooms = [Room(self, path) for path in self.room_paths]
        self.current = 0
        self.room = None

    def load(self, room_name=None):
        """Enter an explicit room, debug room, saved checkpoint, or starting room."""
        if room_name is not None:
            self.enter_room(room_name)
            return
        if config.DEBUG:
            self.enter_room(config.DebugState.room)
            return

        location = self.game.progress.get("save_point")
        self.enter_room(location or "room1")

    def get_room_by_name(self, name):
        """Return the Room matching `name` or raise ValueError."""
        for room in self.rooms:
            if room.name == name:
                return room
        raise ValueError(f"No room corresponding to '{name}'")

    def enter_room(self, room_name, start_obj="Entrance"):
        """Load and activate the named room."""
        self.room = self.get_room_by_name(room_name)
        self.room.load(start_obj)


class Room:
    """Represents a single Tiled map room."""

    def __init__(self, floor, file_path, **kwargs):
        self.floor = floor
        self.game = floor.game
        self.file_path = file_path
        self.scale = 1.5
        self.sprites = pygame.sprite.Group()
        self.start_sprite = None
        self.loaded = False
        self.name = os.path.splitext(os.path.basename(self.file_path))[0]
        self.points = 0

        for key, value in kwargs.items():
            setattr(self, key, value)

    def load(self, start="Entrance"):
        """Clear previous room sprites, load Tiled data, and position the player."""
        self.clear_sprites()
        self.points = 0
        self.load_tiled(start)
        if self.start_sprite is not None:
            self.game.player.set_position(self.start_sprite.rect.center, True)
        else:
            print("There is no starting object")
            self.game.player.set_position((self.width / 2, self.height / 2))

    def load_tiled(self, start="Entrance"):
        """Parse the TMX file, pre-render tile/image layers, and spawn objects."""
        print(f"Loading {self.file_path}")
        self.tiled_data = pytmx.load_pygame(self.file_path, pixelAlpha=True)
        tile_w = self.tiled_data.tilewidth * self.scale
        tile_h = self.tiled_data.tileheight * self.scale
        self.width = self.tiled_data.width * tile_w
        self.height = self.tiled_data.height * tile_h
        self.level_size = (self.width, self.height)
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.image = pygame.Surface(self.level_size)

        for layer in self.tiled_data.visible_layers:
            if isinstance(layer, pytmx.TiledImageLayer):
                layer_img = layer.image
                if hasattr(layer, "offsetx"):
                    offset = (layer.offsetx * self.scale, layer.offsety * self.scale)
                else:
                    offset = (0, 0)
                scaled_size = (
                    layer_img.get_width() * self.scale,
                    layer_img.get_height() * self.scale,
                )
                self.image.blit(pygame.transform.scale(layer_img, scaled_size), offset)
            elif isinstance(layer, pytmx.TiledTileLayer):
                get_tile = self.tiled_data.get_tile_image_by_gid
                for x, y, gid in layer:
                    tile_image = get_tile(gid)
                    if tile_image is not None:
                        scaled_tile = pygame.transform.scale(tile_image, (tile_w, tile_h))
                        self.image.blit(scaled_tile, (x * tile_w, y * tile_h))

        self.load_tiled_objects(start)

    def load_tiled_objects(self, start="Entrance"):
        """Instantiate registered world objects and enemies from Tiled object data."""
        for obj_t in self.tiled_data.objects:
            obj_t.x *= self.scale
            obj_t.y *= self.scale
            obj_t.width *= self.scale
            obj_t.height *= self.scale
            if hasattr(obj_t, "points"):
                obj_t.points = [pygame.Vector2(point) * self.scale for point in obj_t.points]
                obj_t.points = obj_t.apply_transformations()

            obj_cls = getattr(world_objects, obj_t.name, None)
            if obj_cls is not None:
                instance = obj_cls(self.game, obj_t)
                if obj_t.name == start:
                    self.start_sprite = instance
                self.sprites.add(instance)
                continue

            enemy_cls = getattr(enemies, obj_t.name, None)
            if enemy_cls is not None:
                self.sprites.add(enemy_cls(self.game, obj_t))
            else:
                print(f"Tiled Object '{obj_t.name}' is not defined")

    def blit(self, img, pos, center=False):
        """Draw a surface onto the room background (used for death splatters)."""
        if center:
            self.image.blit(img, img.get_rect(center=pos).topleft)
        else:
            self.image.blit(img, pos)

    def get_obj_by_id(self, obj_id):
        """Return the raw Tiled object matching `obj_id`, or None."""
        for obj in self.tiled_data.objects:
            if obj.id == obj_id:
                return obj
        return None

    def clear_sprites(self):
        """Kill all sprites tracked by this room."""
        for sprite in list(self.sprites):
            sprite.kill()

    def get_id(self):
        """Return a unique floor/room identifier string."""
        return f"{self.floor.name}/{self.name}"
