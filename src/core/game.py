"""Main Game coordinator managing lifecycle, loops, rendering, and state."""

import os
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "hide")

import pygame  # noqa: E402
import pymunk  # noqa: E402
import pymunk.pygame_util  # noqa: E402
from pygame.sprite import Group  # noqa: E402

from src.core import audio, balance, config, events, persistence  # noqa: E402
from src.core import input as game_input  # noqa: E402
from src.core.camera import Camera  # noqa: E402
from src.core.character import SaveManager  # noqa: E402
from src.core.config import asset, fonts, now, sound_asset  # noqa: E402
from src.core.display import Display  # noqa: E402
from src.core.physics import Handler  # noqa: E402
from src.core.sprite_groups import Grouper  # noqa: E402
from src.core.test_mode import TestModeController  # noqa: E402
from src.entities import Player  # noqa: E402
from src.graphics import colors  # noqa: E402
from src.graphics.fx import FadeIn, FadeOut  # noqa: E402
from src.ui import hud, menus  # noqa: E402
from src.ui.overlays import (  # noqa: E402
    DialogueOverlay,
    HoverOverlay,
    InventoryOverlay,
    PauseOverlay,
)
from src.ui.widgets import RedButton  # noqa: E402
from src.world import objects  # noqa: E402
from src.world.levels import GameMap  # noqa: E402


class Game:
    """Top-level coordinator owning subsystems, sprites, and the main loop."""

    def __init__(self, test_options=None):
        """Initialize pygame, load saved settings, and configure core subsystems."""
        pygame.init()
        game_input.init_joysticks()
        persistence.load_save(config.SAVE_FILE)
        self.test_mode = TestModeController(self, test_options) if test_options else None

        self.mixer = audio.get_driver()
        self.mixer.set_music_volume(config.music_volume)
        self.mixer.set_fx_volume(config.fx_volume)
        self.antialiasing = config.aalias

        self.display = Display(self)
        self.clock = pygame.time.Clock()
        self.bg = pygame.Surface(self.display.resolution)
        self.fg = pygame.Surface(self.bg.get_size(), pygame.SRCALPHA)
        self.events = []

        self.last_pause = now()
        self.last_reset = now()
        self.last_cam_toggle = now()
        self.current_fps = 0
        self.max_dt = 0.05
        self._frame_dt = 1.0 / config.FPS
        self._physics_accumulator = 0.0
        self.show_fps = config.SHOW_FPS
        self.joystick_disabled = config.joystick_disabled
        self.loading_screen_shown_before = config.LOADING_SCREEN_SHOWN_BEFORE

        display_mode = config.SETTINGS.get("display_mode")
        if display_mode:
            self.display.set_mode(display_mode)

        self.won = False
        self.end = False
        self.pause = False
        self.in_inventory = False
        self.hard_mode = False
        self.points = 0
        self._continue_requested = False

        # Roguelite meta-progression and active run state
        self.save_manager = SaveManager()
        self.character = None
        self.current_depth = 1
        self.has_cavern_key = False
        self.run_gold_earned = 0
        self.run_xp_earned = 0
        self.run_levels_gained = 0
        self._run_outcome = None
        self.player = None

    def new(self):
        """Reset world state, physics space, sprite groups, and entities for a run."""
        self.won = False
        self.end = False
        self.pause = False
        self.in_inventory = False
        self.hard_mode = False
        self.points = 0
        self.has_cavern_key = False
        self.run_gold_earned = 0
        self.run_xp_earned = 0
        self.run_levels_gained = 0
        self._run_outcome = None
        self._continue_requested = False

        # Physics engine
        self.space = pymunk.Space()
        self.space.damping = 0.0002
        self._physics_accumulator = 0.0
        self.handler = Handler(self)
        self.pymunk_options = pymunk.pygame_util.DrawOptions(self.bg)
        self.pymunk_options.transform = pymunk.Transform.translation(0, 0)

        # Sprite groups
        self.groups = Grouper()
        self.layer1 = Group()
        self.layer2 = Group()
        self.layer3 = Group()
        self.fx_layer = Group()
        self.hud_layer = Group()
        self.overlayer = Group()
        self.rend_layers = [self.layer1, self.layer2, self.layer3]
        self.sprites = Group()
        self.p_sprites = Group()
        self.i_sprites = Group()
        self.display.empty_lights()

        # World and entities
        self.map = GameMap(self)
        self.alert_hud = hud.AlertHud(self)
        if self.character is not None:
            saved_inventory = self.character.inventory_json
            equipped_weapon = self.character.equipped_weapon_id
            equipped_offhand = self.character.equipped_offhand_id
            initial_progress = dict(self.character.progress)
        else:
            saved_inventory = config.GAME_STATE.get("player_inventory")
            equipped_weapon = config.GAME_STATE.get("player_equipped_weapon")
            equipped_offhand = config.GAME_STATE.get("player_equipped_weapon2")
            initial_progress = config.GAME_STATE.get("progress", persistence.default_progress())

        self.player = Player(self, saved_inventory, equipped_weapon, equipped_offhand)
        if self.test_mode is not None:
            self.test_mode.grant_all_items(self.player)
        self.cam = Camera(self, self.width(), self.height())
        self.progress = initial_progress

        # Overlays and HUD
        self.inventory_overlay = InventoryOverlay(self)
        self.pause_screen = PauseOverlay(self)
        self.hover_overlay = HoverOverlay(self)
        self.dialogue_screen = DialogueOverlay(self)
        self.stats_info = hud.StatHud(self, border=asset("objects/dialog-frame.png"))
        self.slots = hud.SlotsHud(self)
        self.update_t = now()

    def run(self):
        """Run main menu, character select, and the town <-> cavern roguelite loop."""
        if self.test_mode is not None:
            self._run_test_mode()
            return

        if not config.DEBUG:
            self.menu_loop()

        town_message = ""
        while True:
            if self.character is None:
                selector = menus.CharacterSelectMenu(self)
                if selector.selected_character is None:
                    break
                self.character = selector.selected_character
                town_message = f"Welcome back, {self.character.name}."

            town = menus.TownMenu(self, status_message=town_message)
            if town.action is None:
                break

            action, payload = town.action
            if action == "switch_character":
                self.character = None
                continue
            if action == "enter_cavern":
                town_message = self._run_cavern_expedition(payload)

        self.mixer.stop()
        if self.player is not None:
            self.player.kill()

    def _run_cavern_expedition(self, depth):
        """Execute a single cavern run and return a summary banner for Town."""
        self.current_depth = depth
        self.new()
        self.main_loop()
        self.mixer.stop()

        if self._run_outcome == "retreat":
            self.sync_character_from_run()
            self.character.restore_hearth()
            self.character.refresh_shop_stock()
            self.save_manager.save(self.character)
            summary = (
                f"Retreated from Depth {depth}. "
                f"Kept {self.run_gold_earned}g and {self.run_xp_earned} XP."
            )
        elif self.won:
            self.sync_character_from_run()
            new_depth = self.character.apply_run_victory()
            self.character.refresh_shop_stock()
            self.save_manager.save(self.character)
            summary = (
                f"Victory! Earned {self.run_gold_earned}g, {self.run_xp_earned} XP. "
                f"Depth {new_depth} unlocked!"
            )
        else:
            # Roguelite defeat: keep meta-progression, lose all gold, return to town.
            self.sync_character_from_run()
            lost_gold = self.character.apply_run_defeat()
            self.character.refresh_shop_stock()
            self.save_manager.save(self.character)
            summary = (
                f"Defeated in Depth {depth}. Lost all gold ({lost_gold}g), "
                "kept level, upgrades, and unlocked gear."
            )

        # Roll a Grim Quest-style random town event between runs.
        event = events.roll_town_event(self.character)
        if event is not None:
            event_screen = menus.town.EventView(self, event)
            if event_screen.outcome_text:
                summary = f"{event['title']}: {event_screen.outcome_text}"

        return summary

    def _run_test_mode(self):
        """Launch straight into a sandbox cavern loop without touching real saves."""
        self.character = self.test_mode.create_sandbox_character()
        while True:
            self.current_depth = self.test_mode.depth
            self.new()
            self.main_loop()
            self.mixer.stop()
            if not self.test_mode.consume_reload():
                break
        if self.player is not None:
            self.player.kill()

    def main_loop(self):
        """Execute the active gameplay loop until self.end becomes True."""
        if self.test_mode is not None and self.test_mode.room_name:
            self.map.load_floor(room_name=self.test_mode.room_name)
        elif self.test_mode is not None:
            self.map.load_procedural_cavern(
                depth=self.current_depth,
                seed=self.test_mode.seed,
            )
        elif config.USE_PROCEDURAL_CAVERNS and not config.DEBUG:
            self.map.load_procedural_cavern(depth=self.current_depth)
        else:
            target_room = None if config.DEBUG else balance.room_for_depth(self.current_depth)
            self.map.load_floor(room_name=target_room)
        self.mixer.play_music(sound_asset("Adventure-Piano.mp3"))

        for sprite in self.sprites:
            sprite.start()

        self.display.set_ambient_lighting((10, 10, 10))
        FadeIn(self, speed=6.5)

        while not self.end:
            dt_ms = self.clock.tick(config.FPS)
            self.record_dt(dt_ms)
            self.fg.fill((0, 0, 0, 0))
            self.window_events()
            self.update(dt_ms)

    def update(self, dt):
        """Advance simulation, handle inputs, and render one frame."""
        self.get_fps()
        self.get_pause()
        if self.pause:
            self.p_sprites.update()
        elif self.in_inventory:
            self.i_sprites.update()
            self.game_events()
        else:
            fixed_dt = 1.0 / config.FPS
            self._physics_accumulator = min(
                self._physics_accumulator + self._frame_dt,
                fixed_dt * 4,
            )
            while self._physics_accumulator >= fixed_dt:
                self.space.step(fixed_dt)
                self._physics_accumulator -= fixed_dt
            self.sprites.update()
            self.layer3.update()
            self.game_events()

        self.overlayer.update()
        self.cam.update()
        self.render()
        pygame.display.set_caption(f"{config.TITLE} {self.current_fps}")

    def render(self):
        """Draw visible viewport slice of world, FX, HUD, overlays, and debug layers."""
        room = self.map.floor.room
        cam_x, cam_y = self.cam.camera.topleft
        win_w, win_h = self.width(), self.height()

        # Blit only the visible screen slice of the large cavern surface.
        src_x = max(0, -cam_x)
        src_y = max(0, -cam_y)
        dest_x = max(0, cam_x)
        dest_y = max(0, cam_y)
        copy_w = min(room.width - src_x, win_w - dest_x)
        copy_h = min(room.height - src_y, win_h - dest_y)
        if copy_w < win_w or copy_h < win_h:
            self.bg.fill((0, 0, 0))
        if copy_w > 0 and copy_h > 0:
            self.bg.blit(
                room.image,
                (dest_x, dest_y),
                (src_x, src_y, copy_w, copy_h),
            )

        # Frustum-cull world sprites outside the camera viewport.
        # Multi-segment entities (Beetle chains, GrabPlant) perform their own bounds check.
        cull_rect = pygame.Rect(-cam_x - 160, -cam_y - 160, win_w + 320, win_h + 320)
        apply_rect = self.cam.apply_rect
        for layer in self.rend_layers:
            for sprite in layer:
                if hasattr(sprite, "chain") or hasattr(sprite, "points"):
                    sprite.draw(self.bg, apply_rect)
                    continue
                rect = getattr(sprite, "rect", None)
                if rect is None or cull_rect.colliderect(rect):
                    sprite.draw(self.bg, apply_rect)

        for effect in self.fx_layer:
            self.bg.blit(effect.image, effect.rect)

        # Elements rendered to fg are excluded from shader darkness.
        for sprite in self.hud_layer:
            sprite.draw(self.fg)

        for sprite in self.overlayer:
            if getattr(sprite, "active", False):
                sprite.draw(self.fg)

        if config.DEBUG_PHYSICS:
            if self.test_mode is not None:
                self.test_mode.sync_physics_transform()
            self.space.debug_draw(self.pymunk_options)

        if self.test_mode is not None:
            self.test_mode.draw_hud(self.fg)

        if self.show_fps:
            fps_text = fonts["caption1"].render(
                str(self.current_fps),
                self.antialiasing,
                colors.white,
            )
            self.fg.blit(fps_text, (self.width() - 80, 10))

        if game_input.joystick_enabled and config.DEBUG:
            pos = self.player.cursor.pos
            size = self.player.cursor.size
            pygame.draw.rect(self.fg, (200, 0, 0), (pos.x, pos.y, size.x, size.y))

        self.display.update(self.bg, self.fg)

    def count_particles(self):
        """Print the total active particle count across all particle emitters."""
        print(sum(emitter.get_batch_size() for emitter in self.groups.particle_emitters))

    def game_events(self):
        """Process gameplay hotkeys and check for player death."""
        if self.test_mode is not None:
            self.test_mode.handle_events(self.events)

        if (
            now() - self.last_cam_toggle >= 400
            and game_input.check_key(config.KEY_SET["toggle_cam"])
        ):
            self.toggle_cam()
            self.last_cam_toggle = now()

        if (
            any(
                ev.type == pygame.KEYDOWN and ev.key == config.KEY_SET["inventory"]
                for ev in self.events
            )
            and self.inventory_overlay.can_activate()
        ):
            self.toggle_inventory()

        if self.player.stats.is_dead() and not self.pause:
            self._handle_player_death()

    def _handle_player_death(self):
        """Pause, save, fade out, and present a Return to Town button."""
        self.mixer.play_fx("pHit")
        self.hud_layer.update()
        self.pause = True
        self._run_outcome = "defeat"
        self.save()

        def back_to_town():
            self.end = True

        def on_fade_complete():
            RedButton(self, (400, 440), "Return to Town", back_to_town)

        FadeOut(
            self,
            speed=2.5,
            alpha=40,
            color=colors.dark(colors.red, 60),
            start_delay=540,
            no_kill=True,
            on_end=on_fade_complete,
        )

    def award_gold(self, base_amount):
        """Grant gold scaled by Explorer's Guild rank and spawn pickup feedback."""
        if self.character is None:
            return 0
        amount = int(round(base_amount * self.character.gold_multiplier()))
        self.character.add_gold(amount)
        self.run_gold_earned += amount
        if self.player is not None and amount > 0:
            self.player.combat_parts.particle(
                pygame.Vector2(self.player.rect.center),
                f"+{amount}g",
                True,
            )
        return amount

    def award_enemy_rewards(self, base_xp, base_gold):
        """Grant XP and gold to the active character with town upgrade multipliers."""
        if self.character is None:
            return
        if base_gold > 0:
            self.award_gold(base_gold)
        xp = int(round(base_xp * self.character.xp_multiplier()))
        levels_gained = self.character.gain_xp(xp)
        self.run_xp_earned += xp
        self.run_levels_gained += levels_gained
        if levels_gained > 0 and self.player is not None:
            self.player.stats._health_max = self.character.effective_health_max()
            self.player.stats._health = self.character.effective_health_max()

    def sync_character_from_run(self):
        """Persist current player inventory, health, hearth, and progress to character."""
        if self.character is None or self.player is None:
            return
        self.character.inventory_json = self.player.inventory.serialize()
        self.character.equipped_weapon_id = getattr(self.player.slot1, "id", None)
        self.character.equipped_offhand_id = getattr(self.player.slot2, "id", None)
        self.character.progress = dict(self.progress)
        self.character.current_health = self.player.stats.health
        self.character.current_hearth = self.player.stats.hearth
        for item in self.player.inventory.get_items().values():
            self.character.unlock_gear(item.__class__.__name__)

    def return_to_town(self):
        """Leave the active cavern run early and return to Town keeping earned loot."""
        self.unpause()
        self._run_outcome = "retreat"
        self.end = True

    def unpause(self):
        """Resume gameplay and hide the pause overlay."""
        self.pause = False
        self.pause_screen.deactivate()

    def endgame(self):
        """Unpause and signal the main loop to exit."""
        self.unpause()
        self.end = True

    def reset(self):
        """Tear down active sprites and restart the full game flow."""
        for sprite in list(self.sprites):
            sprite.kill()
        self.sprites.empty()
        for sprite in list(self.p_sprites):
            sprite.kill()
        self.p_sprites.empty()
        self.groups.kill_all()
        self.run()

    def quit(self):
        """Persist state, shut down pygame, and exit the process."""
        self.save()
        pygame.quit()
        sys.exit()

    def save(self, wipe=False):
        """Write current settings and active character/legacy save to disk."""
        if self.test_mode is not None:
            return
        persistence.save_data(config.SAVE_FILE, self, wipe)
        if not wipe and self.character is not None:
            self.sync_character_from_run()
            self.save_manager.save(self.character)

    def wipe_save(self):
        """Clear in-memory saved game state."""
        config.GAME_STATE = {}

    def load_save(self):
        """Reload settings and game state from disk."""
        persistence.load_save(config.SAVE_FILE)

    def width(self):
        """Return the background surface width in pixels."""
        return self.bg.get_width()

    def height(self):
        """Return the background surface height in pixels."""
        return self.bg.get_height()

    def size(self):
        """Return the (width, height) tuple of the game surface."""
        return self.width(), self.height()

    def window_events(self):
        """Drain the pygame event queue and handle window-level events."""
        self.events = pygame.event.get()
        for event in self.events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.display.full_screen:
                    self.display.toggle_fullscreen()
                elif self.in_inventory:
                    self.close_inventory()
                else:
                    self.toggle_pause()

    def get_fps(self):
        """Update and return the rounded current framerate."""
        self.current_fps = round(self.clock.get_fps(), 2)
        return self.current_fps

    def get_mouse_pos(self):
        """Return the mouse position adjusted for display offset."""
        return pygame.Vector2(pygame.mouse.get_pos()) - self.display.get_offset()

    def record_dt(self, dt_ms):
        """Store clamped frame delta time in seconds from `clock.tick()` milliseconds."""
        seconds = max(0.0, dt_ms * 0.001)
        self._frame_dt = min(seconds, self.max_dt)

    def dt(self):
        """Return the clamped last frame duration in seconds."""
        return self._frame_dt

    def dt2(self):
        """Return the clamped last frame duration scaled relative to 60 FPS."""
        return self._frame_dt * 60.0

    def toggle_cam(self):
        """Toggle camera focus target."""
        self.cam.toggle_target()

    def toggle_fps(self):
        """Toggle the on-screen FPS counter."""
        self.show_fps = not self.show_fps

    def toggle_inventory(self):
        """Open or close the inventory overlay."""
        if self.in_inventory:
            self.close_inventory()
        else:
            self.open_inventory()

    def open_inventory(self):
        """Mark inventory open and activate the overlay."""
        self.in_inventory = True
        self.inventory_overlay.activate()

    def close_inventory(self):
        """Mark inventory closed and deactivate the overlay."""
        self.in_inventory = False
        self.inventory_overlay.deactivate()

    def disable_joystick(self):
        """Toggle joystick input enabled state."""
        self.joystick_disabled = not self.joystick_disabled
        config.joystick_disabled = self.joystick_disabled
        game_input.refresh_joysticks()

    def toggle_antialiasing(self):
        """Toggle font antialiasing and rebuild pause overlay components."""
        self.antialiasing = not self.antialiasing
        self.pause_screen.load_components()

    def toggle_pause(self):
        """Toggle pause state subject to a short debounce delay."""
        if now() - self.last_pause >= 160:
            if self.pause:
                self.unpause()
            else:
                self.pause = True
                self.pause_screen.activate()
            self.last_pause = now()

    def get_pause(self):
        """Pause or unpause if the pause hotkey is pressed."""
        if game_input.check_key(config.KEY_SET["pause"]):
            self.toggle_pause()

    def get_sprite_by_lid(self, lid):
        """Return the first sprite matching the given Tiled object id, or None."""
        for sprite in self.sprites:
            if getattr(sprite, "lid", None) == lid:
                return sprite
        return None

    def menu_loop(self):
        """Play intro music and enter the main menu loop."""
        self.mixer.play_music(sound_asset("intro.wav"))
        menus.main(self, loading_screen_on=True)

    def victory_loop(self):
        """Display the victory screen."""
        menus.victory_loop(self)

    def game_over(self):
        """Display the game over screen."""
        menus.game_over(self)

    def refresh(self, bg=None):
        """Clear or repaint the background and foreground render surfaces."""
        if bg:
            self.bg.blit(pygame.transform.scale(bg, self.size()), (0, 0))
        else:
            self.bg.fill((0, 0, 0, 0))
        self.fg.fill((0, 0, 0, 0))

    def get_prefab(self, name):
        """Look up a world object class by name."""
        return getattr(objects, name, None)
