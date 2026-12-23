"""Main Game coordinator managing lifecycle, loops, rendering, and state."""

import os
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "hide")

import pygame  # noqa: E402
import pymunk  # noqa: E402
import pymunk.pygame_util  # noqa: E402
from pygame.sprite import Group  # noqa: E402

from src.core import audio, config, persistence  # noqa: E402
from src.core import input as game_input  # noqa: E402
from src.core.camera import Camera  # noqa: E402
from src.core.config import asset, fonts, now, sound_asset  # noqa: E402
from src.core.display import Display  # noqa: E402
from src.core.physics import Handler  # noqa: E402
from src.core.sprite_groups import Grouper  # noqa: E402
from src.entities import Player  # noqa: E402
from src.graphics import colors  # noqa: E402
from src.graphics.fx import FadeOut  # noqa: E402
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

    def __init__(self):
        """Initialize pygame, load saved settings, and configure core subsystems."""
        pygame.init()
        game_input.init_joysticks()
        persistence.load_save(config.SAVE_FILE)

        self.mixer = audio.get_driver()
        self.mixer.set_music_volume(config.music_volume)
        self.mixer.set_fx_volume(config.fx_volume)
        self.antialiasing = config.aalias

        self.display = Display(self)
        self.clock = pygame.time.Clock()
        self.bg = pygame.Surface(self.display.resolution, pygame.SRCALPHA)
        self.fg = pygame.Surface(self.bg.get_size(), pygame.SRCALPHA)
        self.events = []

        self.last_pause = now()
        self.last_reset = now()
        self.last_cam_toggle = now()
        self.current_fps = 0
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

    def new(self):
        """Reset world state, physics space, sprite groups, and entities for a run."""
        self.won = False
        self.end = False
        self.pause = False
        self.in_inventory = False
        self.hard_mode = False
        self.points = 0
        self._continue_requested = False

        # Physics engine
        self.space = pymunk.Space()
        self.space.damping = 0.0002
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
        self.player = Player(
            self,
            config.GAME_STATE.get("player_inventory"),
            config.GAME_STATE.get("player_equipped_weapon"),
        )
        self.cam = Camera(self, self.width(), self.height())
        self.progress = config.GAME_STATE.get("progress", persistence.default_progress())

        # Overlays and HUD
        self.inventory_overlay = InventoryOverlay(self)
        self.pause_screen = PauseOverlay(self)
        self.hover_overlay = HoverOverlay(self)
        self.dialogue_screen = DialogueOverlay(self)
        self.stats_info = hud.StatHud(self, border=asset("objects/dialog-frame.png"))
        self.slots = hud.SlotsHud(self)
        self.update_t = now()

    def run(self):
        """Run the title/continue menus followed by the main gameplay loop."""
        if not config.DEBUG:
            self.menu_loop()
        menus.SaveContinueMenu(self)

        while True:
            self.new()
            self.main_loop()
            if not self._continue_requested:
                break

        self.mixer.stop()
        self.player.kill()
        if self.won:
            self.victory_loop()
        else:
            self.game_over()

    def main_loop(self):
        """Execute the active gameplay loop until self.end becomes True."""
        self.map.load_floor()
        self.mixer.play_music(sound_asset("Adventure-Piano.mp3"))

        for sprite in self.sprites:
            sprite.start()

        self.display.set_ambient_lighting((10, 10, 10))

        while not self.end:
            dt = self.clock.tick(config.FPS)
            self.refresh()
            self.window_events()
            self.update(dt)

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
            self.space.step(1 / config.FPS)
            self.sprites.update()
            self.layer3.update()
            self.game_events()

        self.overlayer.update()
        self.cam.update()
        self.render()
        pygame.display.set_caption(f"{config.TITLE} {self.current_fps}")

    def render(self):
        """Draw world layers, FX, HUD, overlays, and optional debug overlays."""
        self.bg.blit(self.map.floor.room.image, self.cam.apply(self.map.floor.room))

        for layer in self.rend_layers:
            for sprite in layer:
                sprite.draw(self.bg, self.cam.apply_rect)

        for effect in self.fx_layer:
            self.bg.blit(effect.image, effect.rect)

        # Elements rendered to fg are excluded from shader darkness.
        for sprite in self.hud_layer:
            sprite.draw(self.fg)

        for sprite in self.overlayer:
            if getattr(sprite, "active", False):
                sprite.draw(self.fg)

        if config.DEBUG_PHYSICS:
            self.space.debug_draw(self.pymunk_options)

        if self.show_fps:
            fps_text = fonts["caption1"].render(
                str(self.current_fps),
                self.antialiasing,
                colors.white,
            )
            self.fg.blit(fps_text, (1100, 5))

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
        if (
            now() - self.last_cam_toggle >= 400
            and game_input.check_key(config.KEY_SET["toggle_cam"])
        ):
            self.toggle_cam()
            self.last_cam_toggle = now()

        if (
            game_input.check_key(config.KEY_SET["inventory"])
            and self.inventory_overlay.can_activate()
        ):
            self.toggle_inventory()

        if self.player.stats.is_dead() and not self.pause:
            self._handle_player_death()

    def _handle_player_death(self):
        """Pause, save, fade out, and present continue or menu buttons."""
        self.mixer.play_fx("pHit")
        self.hud_layer.update()
        self.pause = True
        self.save()

        def continue_run():
            config.GAME_STATE["player_inventory"] = self.player.inventory.serialize()
            config.GAME_STATE["progress"] = self.progress
            config.GAME_STATE["player_equipped_weapon"] = getattr(self.player.slot1, "id", None)
            self._continue_requested = True
            self.end = True

        def return_to_menu():
            self._continue_requested = False
            self.end = True

        def on_fade_complete():
            RedButton(self, (400, 400), "Continue", continue_run)
            RedButton(self, (400, 500), "Return to menu", return_to_menu)

        FadeOut(
            self,
            speed=2.5,
            alpha=40,
            color=colors.dark(colors.red, 60),
            start_delay=540,
            no_kill=True,
            on_end=on_fade_complete,
        )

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
        """Write current settings and game progress to the save file."""
        persistence.save_data(config.SAVE_FILE, self, wipe)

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
                else:
                    self.toggle_pause()

    def get_fps(self):
        """Update and return the rounded current framerate."""
        self.current_fps = round(self.clock.get_fps(), 2)
        return self.current_fps

    def get_mouse_pos(self):
        """Return the mouse position adjusted for display offset."""
        return pygame.Vector2(pygame.mouse.get_pos()) - self.display.get_offset()

    def dt(self):
        """Return the last frame duration in seconds."""
        return self.clock.get_time() * 0.001

    def dt2(self):
        """Return the last frame duration scaled relative to 60 FPS."""
        return self.clock.get_time() * 0.06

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
