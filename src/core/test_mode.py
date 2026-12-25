"""Developer test mode controller for fast sandbox testing of rooms, items, and enemies.

Launch directly via CLI:
    uv run python main.py --test
    uv run python main.py --test --depth 3 --seed 42 --all-items
    uv run python main.py --test --room room1 --enemy FireBeetle --invincible
"""

import argparse
import os

import pygame
import pymunk

from src import items
from src.core import config
from src.core.character import CharacterSave
from src.core.config import fonts
from src.entities import enemies
from src.graphics import colors
from src.util import ObjT

ENEMY_ROSTER = (
    ("Beetle", enemies.Beetle),
    ("Bat", enemies.Bat),
    ("FireBeetle", enemies.FireBeetle),
    ("SilverBeetle", enemies.SilverBeetle),
    ("BoomBug", enemies.BoomBug),
    ("DemonBat", enemies.DemonBat),
    ("RockCreature", enemies.RockCreature),
    ("Ankheg", enemies.Ankheg),
    ("GrabPlant", enemies.GrabPlant),
    ("GlowTick", enemies.GlowTick),
    ("SoulDevourer", enemies.SoulDevourer),
)

_ABSTRACT_ITEMS = {"Item", "Weapon", "Wearable", "Note"}


def parse_cli_args(argv=None):
    """Parse optional command-line flags for developer test mode."""
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument(
        "--test",
        action="store_true",
        help="Skip menus/town and jump straight into the sandbox test cavern.",
    )
    parser.add_argument("--depth", type=int, default=1, help="Procedural cavern depth.")
    parser.add_argument("--seed", type=int, default=None, help="Fixed procedural cavern seed.")
    parser.add_argument(
        "--room",
        type=str,
        default=None,
        help="Load a specific Tiled room name instead of a procedural cavern.",
    )
    parser.add_argument(
        "--all-items",
        action="store_true",
        help="Populate inventory with every concrete item (enabled automatically with --test).",
    )
    parser.add_argument(
        "--enemy",
        type=str,
        default=None,
        help="Set the initially selected enemy class for F4 spawning.",
    )
    parser.add_argument(
        "--invincible",
        action="store_true",
        help="Start test mode with God Mode enabled (no HP or Hearth loss).",
    )
    parser.add_argument(
        "--no-shader",
        action="store_true",
        help="Disable the GLSL cavern wall shader (use CPU fallback renderer).",
    )
    args, _unknown = parser.parse_known_args(argv)
    if os.environ.get("TEST_MODE") == "1":
        args.test = True
    return args


class TestModeController:
    """Handles sandbox hotkeys, enemy spawning, god mode, and compact HUD overlay."""

    def __init__(self, game, options):
        self.game = game
        self.depth = max(1, int(options.depth))
        self.seed = options.seed
        self.room_name = options.room
        self.god_mode = bool(options.invincible)
        self.show_hud = True
        self.enemy_index = 0
        self.last_message = "Test Mode active — F1 toggles panel, TAB opens all items."
        self._reload_requested = False

        if options.no_shader:
            config.USE_CAVERN_SHADER = False

        if options.enemy:
            for idx, (label, _cls) in enumerate(ENEMY_ROSTER):
                if label.lower() == options.enemy.lower():
                    self.enemy_index = idx
                    break

    def create_sandbox_character(self):
        """Return an in-memory character profile that never writes to real saves."""
        char = CharacterSave(
            name="TestDelver",
            gold=9999,
            level=5,
            depth=max(10, self.depth),
        )
        char.permanent_stats["health_max"] = 120
        char.permanent_stats["stamina_max"] = 100
        char.permanent_stats["hearth_max"] = 200
        char.current_health = char.effective_health_max()
        char.current_hearth = char.effective_hearth_max()
        return char

    def grant_all_items(self, player):
        """Populate `player.inventory` with every concrete exported item class."""
        existing_classes = {
            item.__class__.__name__ for item in player.inventory.get_items().values()
        }
        sword = None
        shield = None
        for name in items.__all__:
            if name in _ABSTRACT_ITEMS or name in existing_classes:
                continue
            instance = getattr(items, name)()
            player.inventory.add_item(instance)
            if name == "Sword":
                sword = instance
            elif name == "IronHeater":
                shield = instance

        if sword is not None:
            player.slot1 = sword
        if shield is not None:
            player.slot2 = shield

    def selected_enemy(self):
        """Return the currently selected (label, class) pair for F4 spawning."""
        return ENEMY_ROSTER[self.enemy_index]

    def handle_events(self, events):
        """Process test-mode function-key shortcuts."""
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            mods = pygame.key.get_mods()
            if event.key == pygame.K_F1:
                self.show_hud = not self.show_hud
            elif event.key == pygame.K_F2:
                self.god_mode = not self.god_mode
                self.last_message = f"God Mode: {'ON' if self.god_mode else 'OFF'}"
            elif event.key == pygame.K_F3:
                config.DEBUG_PHYSICS = not config.DEBUG_PHYSICS
                state = "ON" if config.DEBUG_PHYSICS else "OFF"
                self.last_message = f"Physics Colliders: {state}"
            elif event.key == pygame.K_F4:
                self.spawn_enemy_at_cursor()
            elif event.key == pygame.K_F5:
                step = -1 if (mods & pygame.KMOD_SHIFT) else 1
                self.enemy_index = (self.enemy_index + step) % len(ENEMY_ROSTER)
                label, _cls = self.selected_enemy()
                self.last_message = f"Selected enemy: {label}"
            elif event.key == pygame.K_F6:
                self.game.has_cavern_key = True
                self.last_message = "Seal Key granted — exit portal unlocked!"
            elif event.key == pygame.K_F7:
                if mods & pygame.KMOD_SHIFT:
                    self.depth += 1
                self.seed = None
                self.room_name = None
                self._reload_requested = True
                self.game.end = True
                self.last_message = f"Reloading Depth {self.depth}..."
            elif event.key == pygame.K_F8:
                killed = self.kill_all_enemies()
                self.last_message = f"Cleared {killed} enemies."
            elif event.key == pygame.K_F9:
                self.full_restore()
                self.last_message = "Restored HP, Stamina, and Hearth."
            elif event.key == pygame.K_F10:
                self.depth += 1
                self.seed = None
                self.room_name = None
                self._reload_requested = True
                self.game.end = True
                self.last_message = f"Advancing to Depth {self.depth}..."

    def consume_reload(self):
        """Return True once if F7/F10 requested a fresh cavern load."""
        if self._reload_requested:
            self._reload_requested = False
            return True
        return False

    def spawn_enemy_at_cursor(self):
        """Spawn the currently selected enemy at the mouse world position."""
        label, enemy_cls = self.selected_enemy()
        cam_x, cam_y = self.game.cam.camera.topleft
        mouse_pos = self.game.get_mouse_pos()
        world_x = mouse_pos.x - cam_x
        world_y = mouse_pos.y - cam_y
        obj = ObjT(
            x=world_x,
            y=world_y,
            width=48,
            height=48,
            id=f"test_spawn_{label}_{pygame.time.get_ticks()}",
        )
        enemy = enemy_cls(self.game, obj)
        enemy.start()
        self.game.map.floor.room.sprites.add(enemy)
        self.last_message = f"Spawned {label} at ({int(world_x)}, {int(world_y)})"

    def kill_all_enemies(self):
        """Kill all active enemies in the room and return how many were removed."""
        enemies_list = list(self.game.groups.enemies)
        for enemy in enemies_list:
            enemy.kill()
        return len(enemies_list)

    def full_restore(self):
        """Restore player health, stamina, and Hearth to maximum."""
        stats = self.game.player.stats
        stats._health = stats.health_max
        stats._stamina = stats.stamina_max
        stats._hearth = stats.hearth_max

    def sync_physics_transform(self):
        """Align pymunk debug draw overlay with the active camera translation."""
        cam_x, cam_y = self.game.cam.camera.topleft
        self.game.pymunk_options.transform = pymunk.Transform.translation(cam_x, cam_y)

    def draw_hud(self, surface):
        """Draw compact translucent test-mode panel on the foreground surface."""
        if not self.show_hud:
            return
        room = self.game.map.floor.room
        seed_label = getattr(getattr(room, "data", None), "seed", "Tiled")
        enemy_label, _cls = self.selected_enemy()
        lines = [
            (
                f"TEST MODE  |  Depth {self.depth}  |  "
                f"Seed: {seed_label}  |  FPS: {self.game.current_fps}"
            ),
            (
                f"Enemies: {len(self.game.groups.enemies)}  |  "
                f"God: {'ON' if self.god_mode else 'off'}  |  "
                f"Colliders: {'ON' if config.DEBUG_PHYSICS else 'off'}"
            ),
            f"F1 HUD  F2 God  F3 Colliders  F4 Spawn ({enemy_label})  F5 Next Enemy",
            "F6 Key  F7 Regen  F8 Clear  F9 Heal  F10 Depth+1  TAB Items",
        ]
        if self.last_message:
            lines.append(self.last_message)

        font = fonts["hover"]
        rendered = [font.render(line, self.game.antialiasing, colors.mist_white) for line in lines]
        panel_w = max(s.get_width() for s in rendered) + 20
        panel_h = len(rendered) * 18 + 14
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (12, 12, 18, 190), panel.get_rect(), 0, 6)
        pygame.draw.rect(panel, colors.amber, panel.get_rect(), 1, 6)
        for idx, surf in enumerate(rendered):
            panel.blit(surf, (10, 7 + idx * 18))
        surface.blit(panel, (12, 12))
