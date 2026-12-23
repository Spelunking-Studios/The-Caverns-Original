"""Display window and 2D lighting engine wrapper."""

import pygame
import pygame_light2d as pl2d
from pygame_light2d import LightingEngine

from src.core import config
from src.core.config import CURSOR_PATH, ICON_PATH, TITLE, now


class Display:
    """Manages window resolution, fullscreen toggling, cursor, and lighting."""

    def __init__(self, game):
        self.game = game
        self.resolution = self.get_modes()[0]
        pygame.display.set_caption(TITLE)
        self.full_screen = False
        self.last_pressed_fullscreen = 0
        self.light_engine = None
        self.set_mode(self.resolution)

        self.cursor = False
        self.cursor_tex = None
        if CURSOR_PATH:
            cursor_surface = pygame.image.load(CURSOR_PATH)
            self.cursor = pygame.transform.scale(cursor_surface, (16, 16))
            pygame.mouse.set_visible(False)
            self.cursor_tex = self.light_engine.surface_to_texture(self.cursor)

        if config.DEBUG:
            modes = pygame.display.get_desktop_sizes()
            print(f"Game running at {self.resolution} with possible resolutions {modes}")

    def add_shader(self, vert, frag):
        """Load a vertex/fragment shader pair from disk."""
        return self.light_engine.graphics.load_shader_from_path(vert, frag)

    def add_light(self, light):
        """Register a point light with the lighting engine."""
        self.light_engine.lights.append(light)

    def remove_light(self, light):
        """Remove a point light from the lighting engine."""
        if light in self.light_engine.lights:
            self.light_engine.lights.remove(light)

    def empty_lights(self):
        """Remove all lights from the lighting engine."""
        self.light_engine.lights.clear()

    def set_ambient_lighting(self, color):
        """Set ambient RGB lighting from a 3-tuple."""
        self.light_engine.set_ambient(*color)

    def set_ambient(self, *args):
        """Set ambient RGB lighting from positional arguments."""
        self.light_engine.set_ambient(*args)

    def check_fullscreen_toggle(self):
        """Toggle fullscreen if the fullscreen hotkey is pressed past cooldown."""
        keys = pygame.key.get_pressed()
        if (
            now() - self.last_pressed_fullscreen > 200
            and keys[config.KEY_SET["fullscreen"]]
        ):
            self.last_pressed_fullscreen = now()
            self.toggle_fullscreen()

    def toggle_fullscreen(self):
        """Switch between fullscreen and windowed modes."""
        self.full_screen = not self.full_screen
        pygame.display.toggle_fullscreen()
        pygame.display.set_icon(pygame.image.load(ICON_PATH))

    def update(self, bg, fg=None):
        """Composite background, foreground, and custom cursor through the shader engine."""
        self.check_fullscreen_toggle()
        self.light_engine.clear(0, 0, 0)

        target_rect = pygame.Rect(0, 0, *self.resolution)

        if bg is not None:
            bg_tex = self.light_engine.surface_to_texture(bg)
            self.light_engine.render_texture(
                bg_tex,
                pl2d.BACKGROUND,
                target_rect,
                pygame.Rect(0, 0, bg_tex.width, bg_tex.height),
            )
            bg_tex.release()

        if fg is not None:
            fg_tex = self.light_engine.surface_to_texture(fg)
            self.light_engine.render_texture(
                fg_tex,
                pl2d.FOREGROUND,
                target_rect,
                pygame.Rect(0, 0, fg_tex.width, fg_tex.height),
            )
            fg_tex.release()

        if self.cursor and self.cursor_tex is not None:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            cursor_rect = pygame.Rect(mouse_x, mouse_y, *self.cursor.get_size())
            self.light_engine.render_texture(
                self.cursor_tex,
                pl2d.FOREGROUND,
                cursor_rect,
                cursor_rect.move_to(topleft=(0, 0)),
            )

        self.light_engine.render()
        pygame.display.flip()

    def get_size(self):
        """Return the current display resolution tuple."""
        return self.resolution

    def get_offset(self):
        """Return the viewport offset tuple."""
        return (0, 0)

    def get_modes(self):
        """Return available desktop display resolutions."""
        return pygame.display.get_desktop_sizes()

    def get_mode(self):
        """Return the active display resolution."""
        return self.resolution

    def set_mode(self, mode):
        """Resize rendering surfaces and reinitialize the lighting engine."""
        self.resolution = mode
        self.game.bg = pygame.Surface(self.resolution, pygame.SRCALPHA)
        self.game.fg = pygame.Surface(self.resolution, pygame.SRCALPHA)
        self.light_engine = LightingEngine(self.resolution, self.resolution, (160, 90))
        self.light_engine.set_ambient(255, 255, 255)
        if getattr(self, "cursor", False):
            self.cursor_tex = self.light_engine.surface_to_texture(self.cursor)
