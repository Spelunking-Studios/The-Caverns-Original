"""ProceduralRoom: drop-in Room replacement backed by cellular automata + pymunk."""

import random

import pygame
import pymunk

from src.core import balance, config
from src.core.physics import CollisionType
from src.entities import enemies
from src.graphics.sprite import Sprite
from src.util import ObjT
from src.world import objects as world_objects

from .generator import FLOOR, config_for_depth, generate_cavern
from .renderer import bake_cavern_surface

# Item class names eligible for procedural chest loot.
CHEST_LOOT_POOL = (
    "Sword",
    "Axe",
    "Mace",
    "Glaive",
    "Bow",
    "Crossbow",
    "ThrowingKnives",
    "Wand",
    "WoodenBuckler",
    "WoodenTarge",
    "WoodenHeater",
    "WoodenKite",
    "WoodenScutum",
    "IronBuckler",
    "IronTarge",
    "IronHeater",
    "NecklaceOfHealth",
    "NecklaceOfChance",
    "NecklaceOfResistance",
    "AmuletOfLife",
    "AmuletOfTheOdds",
    "AmuletOfPurity",
    "TalismanOfProtection",
    "GlovesOfDefense",
    "GlovesOfStrength",
    "GlovesOfFerocity",
    "BracersOfStone",
    "BracersOfTheGiants",
    "BracersOfSavagery",
    "GamblersGauntlet",
    "BootsOfSpeed",
    "SturdyBoots",
    "BootsOfPersistence",
    "AgileBoots",
    "ReinforcedBoots",
    "BootsOfMobility",
    "AdventurerBoots",
)

ENEMY_TIERS = {
    1: (enemies.Beetle, enemies.Bat),
    2: (enemies.FireBeetle, enemies.SilverBeetle, enemies.BoomBug, enemies.DemonBat),
    3: (enemies.RockCreature, enemies.FireBeetle, enemies.SilverBeetle, enemies.DemonBat),
}

# Early depths exclude BoomBugs and Demon Bats so newcomers face fairer encounters.
EARLY_ENEMY_TIERS = {
    1: (enemies.Beetle, enemies.Bat),
    2: (enemies.FireBeetle, enemies.SilverBeetle),
    3: (enemies.RockCreature, enemies.FireBeetle, enemies.SilverBeetle),
}


class ProceduralWallBody(Sprite):
    """Holds static pymunk shapes for a procedural cavern so cleanup removes them cleanly."""

    def __init__(self, game, shapes):
        self.game = game
        self.groups = (game.sprites, game.groups.colliders)
        super().__init__(self.groups)
        self.shapes = list(shapes)
        self.rect = pygame.Rect(0, 0, 1, 1)

    def draw(self, ctx, transform=None):
        """Wall geometry is baked directly into ProceduralRoom.image."""

    def kill(self):
        """Remove all static pymunk shapes registered by this holder."""
        for shape in self.shapes:
            if shape in self.game.space.shapes:
                self.game.space.remove(shape)
        self.shapes.clear()
        super().kill()


class ProceduralRoom:
    """Drop-in replacement for `Room` generated from cellular automata."""

    def __init__(
        self,
        floor,
        depth=1,
        seed=None,
        tile_size=None,
        collider_mode=None,
        config=None,
    ):
        self.floor = floor
        self.game = floor.game
        self.depth = depth
        self.seed = seed
        self.tile_size = tile_size or balance.CAVERN_TILE_SIZE
        self.collider_mode = collider_mode or balance.CAVERN_COLLIDER_MODE
        self.config = config or config_for_depth(depth)
        self.name = f"cavern_depth_{depth}"
        self.sprites = pygame.sprite.Group()
        self.start_sprite = None
        self.data = None
        self.points = 0
        self.loaded = False

    def _tile_center(self, tile):
        tx, ty = tile
        return (
            tx * self.tile_size + self.tile_size / 2,
            ty * self.tile_size + self.tile_size / 2,
        )

    def load(self, start="Entrance"):
        """Generate the cavern, bake terrain, build pymunk colliders, and spawn entities."""
        self.clear_sprites()
        self.points = 0

        self.data = generate_cavern(self.config, seed=self.seed)
        print(
            f"Generated {self.config.name} | seed={self.data.seed} "
            f"floor={self.data.floor_count} "
            f"rects={len(self.data.merged_rects)} "
            f"segs={len(self.data.boundary_segments)} "
            f"max_dist={self.data.max_distance}"
        )

        self.width = self.config.width * self.tile_size
        self.height = self.config.height * self.tile_size
        self.level_size = (self.width, self.height)
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.image = self._bake_terrain()
        if pygame.display.get_surface() is not None:
            self.image = self.image.convert()

        self._build_colliders()
        self._build_wander_zones()
        self._spawn_entities()
        print(
            f"  Spawned {self.spawned_enemy_count} enemies "
            f"(CR {self.challenge_rating_used}/{self.data.config.challenge_rating})"
        )

        if self.start_sprite is not None:
            self.game.player.set_position(self.start_sprite.rect.center, True)
        else:
            self.game.player.set_position((self.width / 2, self.height / 2), True)

        self.loaded = True

    def _bake_terrain(self):
        """Bake cavern terrain using the GLSL pixel shader, falling back to CPU."""
        if config.USE_CAVERN_SHADER:
            try:
                from src.graphics.shaders import render_cavern_with_shader

                # Share the live lighting engine GL context when available.
                display = getattr(self.game, "display", None)
                engine = getattr(display, "light_engine", None)
                gl_ctx = getattr(engine, "ctx", None)
                return render_cavern_with_shader(
                    self.data,
                    tile_size=self.tile_size,
                    pixel_scale=config.CAVERN_PIXEL_SCALE,
                    ctx=gl_ctx,
                )
            except Exception as exc:
                print(f"Cavern shader unavailable ({exc}); falling back to CPU renderer.")
        return bake_cavern_surface(self.data, tile_size=self.tile_size)

    def _build_colliders(self):
        """Register static pymunk wall colliders using merged rects or boundary segments."""
        shapes = []
        space = self.game.space
        static_body = space.static_body
        ts = self.tile_size

        if self.collider_mode == "segments":
            for (x1, y1), (x2, y2) in self.data.boundary_segments:
                shape = pymunk.Segment(
                    static_body,
                    (x1 * ts, y1 * ts),
                    (x2 * ts, y2 * ts),
                    radius=2.0,
                )
                shape.friction = 0.5
                shape.collision_type = CollisionType.WALL
                space.add(shape)
                shapes.append(shape)
        else:
            for rx, ry, rw, rh in self.data.merged_rects:
                left = rx * ts
                top = ry * ts
                right = left + rw * ts
                bottom = top + rh * ts
                vertices = [
                    (left, top),
                    (right, top),
                    (right, bottom),
                    (left, bottom),
                ]
                shape = pymunk.Poly(static_body, vertices)
                shape.friction = 0.5
                shape.collision_type = CollisionType.WALL
                space.add(shape)
                shapes.append(shape)

        holder = ProceduralWallBody(self.game, shapes)
        self.sprites.add(holder)

    def _build_wander_zones(self):
        """Place lightweight Zone markers over sampled floor tiles for enemy wandering."""
        rng = random.Random(self.data.seed ^ 0xBEEF)
        floor_tiles = [
            tile for tile in self.data.distances
            if self.data.grid[tile[1]][tile[0]] == FLOOR
        ]
        sample_count = min(14, len(floor_tiles))
        for tile in rng.sample(floor_tiles, k=sample_count):
            cx, cy = self._tile_center(tile)
            zone_obj = ObjT(
                x=cx - self.tile_size / 2,
                y=cy - self.tile_size / 2,
                width=self.tile_size,
                height=self.tile_size,
                id=f"proc_zone_{tile[0]}_{tile[1]}",
            )
            self.sprites.add(world_objects.Zone(self.game, zone_obj))

    def _pick_chest_item(self, rng):
        """Pick an unowned gear class name for a chest, falling back to Gold."""
        character = getattr(self.game, "character", None)
        unlocked = set(character.unlocked_gear) if character is not None else set()
        candidates = [name for name in CHEST_LOOT_POOL if name not in unlocked]
        if candidates:
            return rng.choice(candidates), None
        return "Gold", 25 * self.depth

    def _spawn_entities(self):
        """Spawn entrance, exit portal, Seal Key, chests, campfires, fungus, and enemies."""
        rng = random.Random(self.data.seed ^ 0x1234)
        ts = self.tile_size
        remaining_cr = self.data.config.challenge_rating
        cr_used = 0
        spawned_enemies = 0

        for marker in self.data.markers:
            cx, cy = self._tile_center(marker.tile)
            if marker.kind == "entrance":
                obj = ObjT(x=cx - ts / 2, y=cy - ts / 2, width=ts, height=ts, id="proc_entrance")
                entrance = world_objects.Entrance(self.game, obj)
                self.start_sprite = entrance
                self.sprites.add(entrance)

                exit_obj = ObjT(
                    x=cx - ts * 0.75,
                    y=cy - ts * 0.75,
                    width=ts * 1.5,
                    height=ts * 1.5,
                    id="proc_exit",
                )
                self.sprites.add(world_objects.CavernExit(self.game, exit_obj))

            elif marker.kind == "key":
                key_obj = ObjT(x=cx, y=cy, width=ts, height=ts, id="proc_key")
                self.sprites.add(world_objects.CavernKey(self.game, key_obj))

            elif marker.kind == "chest":
                item_name, arg = self._pick_chest_item(rng)
                props = {"item": item_name}
                if arg is not None:
                    props["argument"] = arg
                chest_obj = ObjT(
                    x=cx - 32,
                    y=cy - 32,
                    width=64,
                    height=64,
                    id=f"proc_chest_{marker.tile[0]}_{marker.tile[1]}",
                    **props,
                )
                self.sprites.add(world_objects.Chest(self.game, chest_obj))

            elif marker.kind == "campfire":
                fire_obj = ObjT(
                    x=cx,
                    y=cy,
                    width=64,
                    height=64,
                    id=f"proc_fire_{marker.tile[0]}_{marker.tile[1]}",
                )
                self.sprites.add(world_objects.SavePoint(self.game, fire_obj))

            elif marker.kind == "fungus":
                fungus_obj = ObjT(
                    x=cx,
                    y=cy,
                    width=ts,
                    height=ts,
                    id=f"proc_fungus_{marker.tile[0]}_{marker.tile[1]}",
                )
                self.sprites.add(world_objects.Fungus(self.game, fungus_obj))

            elif marker.kind == "enemy":
                if remaining_cr <= 0:
                    continue
                tier_table = EARLY_ENEMY_TIERS if self.depth <= 2 else ENEMY_TIERS
                tier_pool = tier_table.get(marker.tier, tier_table[1])
                affordable = [
                    cls for cls in tier_pool
                    if getattr(cls, "challenge_rating", 1) <= remaining_cr
                ]
                if not affordable:
                    continue
                enemy_cls = rng.choice(affordable)
                enemy_cr = getattr(enemy_cls, "challenge_rating", 1)
                remaining_cr -= enemy_cr
                cr_used += enemy_cr
                spawned_enemies += 1
                enemy_obj = ObjT(
                    x=cx,
                    y=cy,
                    width=ts,
                    height=ts,
                    id=f"proc_enemy_{marker.tile[0]}_{marker.tile[1]}",
                )
                enemy = enemy_cls(self.game, enemy_obj)
                enemy.start()
                self.sprites.add(enemy)

        self.challenge_rating_used = cr_used
        self.spawned_enemy_count = spawned_enemies

    def blit(self, img, pos, center=False):
        """Stamp death splatters or decals onto the baked cavern floor surface."""
        if center:
            self.image.blit(img, img.get_rect(center=pos).topleft)
        else:
            self.image.blit(img, pos)

    def get_obj_by_id(self, obj_id):
        """Stub matching Room.get_obj_by_id()."""
        return None

    def clear_sprites(self):
        """Kill all sprites owned by this procedural room."""
        for sprite in list(self.sprites):
            sprite.kill()

    def get_id(self):
        """Return a unique run/seed identifier string."""
        seed_label = self.data.seed if self.data is not None else "unloaded"
        return f"procedural/depth_{self.depth}_seed_{seed_label}"
