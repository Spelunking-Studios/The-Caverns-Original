"""Sprite animation controllers and surface-based visual effects."""

import math

import pygame

from src.core.config import now
from src.graphics import colors
from src.graphics.sprite import Sprite
from src.graphics.spritesheet import Spritesheet


class PlayerAnimation:
    """Frame animation controller tailored to the player sprite and hit masks."""

    def __init__(self, sprite):
        self.sprite = sprite
        self.frame_x = 0
        self.delay = 50
        self.scale_x = 1
        self.scale_y = 1
        self.img_sheet = {
            name: Spritesheet(path)
            for name, path in sprite.img_sheet.items()
        }
        self.mode = "default"
        self.last_tick = pygame.time.get_ticks()
        self.image_effects = pygame.sprite.Group()
        self.tile_size = self.img_sheet[self.mode].height

    def update(self):
        """Advance animation frame, apply scaling, rotation, and active FX."""
        current_ticks = pygame.time.get_ticks()
        sheet = self.img_sheet[self.mode]
        if current_ticks - self.last_tick >= self.delay:
            self.frame_x += self.tile_size
            self.last_tick = current_ticks
            if self.frame_x > int(sheet.width - self.tile_size):
                self.frame_x = 0
                if self.mode != "default":
                    self.set_mode()
                    self.sprite.mask.clear()

        sheet = self.img_sheet[self.mode]
        image = sheet.get_image(self.frame_x, 0, self.tile_size, self.tile_size)
        if self.scale_x != 1 or self.scale_y != 1:
            size = (
                int(self.tile_size * self.scale_x),
                int(self.tile_size * self.scale_y),
            )
            image = pygame.transform.scale(image, size)
        self.sprite.image = image
        self.sprite.rot_center()
        self.apply_fx()

    def scale(self, x, y=None):
        """Set animation output scale factors."""
        self.scale_x = x
        self.scale_y = x if y is None else y

    def get_first_frame(self):
        """Return the first frame of the current animation mode."""
        return self.img_sheet[self.mode].get_image(0, 0, self.tile_size, self.tile_size)

    def apply_fx(self):
        """Update and apply all attached image effects to the sprite."""
        for effect in list(self.image_effects):
            effect.update()
            effect.apply(self.sprite.image)

    def fx(self, effect):
        """Attach a surface effect to this animation."""
        self.image_effects.add(effect)

    def get_mask(self, name):
        """Return a rotated collision mask from the named mask spritesheet."""
        sheet = self.img_sheet[name]
        img = sheet.get_image(self.frame_x, 0, self.tile_size, self.tile_size)
        img = self.sprite.rot_image(img)
        return pygame.mask.from_surface(img, True)

    def set_mode(self, mode="default", delay=60):
        """Switch to a named animation mode and reset the frame cursor."""
        if self.mode != mode:
            if mode in self.img_sheet:
                self.mode = mode
            else:
                print(f"Mode '{mode}' does not exist for {self.sprite.__class__}")
            self.tile_size = self.img_sheet[self.mode].height
            self.frame_x = 0
            self.delay = delay


class BasicAnimation:
    """Cached spritesheet animation controller for general sprites."""

    cache = {}

    def __init__(self, sprite, **kwargs):
        self.sprite = sprite
        self.frame_x = 0
        self.delay = 120
        self.scale_x = 1
        self.scale_y = 1
        self.angle = 0
        self.mode = "main"
        self.last_tick = pygame.time.get_ticks()
        self.image_effects = pygame.sprite.Group()

        sprite_type = type(sprite)
        if sprite_type in self.cache:
            self.img_sheet = self.cache[sprite_type]
        else:
            self.img_sheet = {
                name: Spritesheet(path)
                for name, path in sprite.img_sheet.items()
            }
            self.cache[sprite_type] = self.img_sheet

        self.tile_size = self.img_sheet[self.mode].height

        for key, value in kwargs.items():
            setattr(self, key, value)

    def get_first_frame(self):
        """Return the first frame of the current mode."""
        return self.img_sheet[self.mode].get_image(0, 0, self.tile_size, self.tile_size)

    def update(self):
        """Advance animation frame, scale, rotate, and apply effects."""
        current_ticks = pygame.time.get_ticks()
        sheet = self.img_sheet[self.mode]
        if current_ticks - self.last_tick >= self.delay:
            self.frame_x += self.tile_size
            self.last_tick = current_ticks
            if self.frame_x > int(sheet.width - self.tile_size):
                self.frame_x = 0

        image = sheet.get_image(self.frame_x, 0, self.tile_size, self.tile_size)
        if self.scale_x != 1 or self.scale_y != 1:
            size = (
                int(self.tile_size * self.scale_x),
                int(self.tile_size * self.scale_y),
            )
            image = pygame.transform.scale(image, size)
        self.sprite.image = image
        if self.angle != 0:
            self.rotate_center()
        self.apply_fx()

    def scale(self, x, y=None):
        """Set animation output scale factors."""
        self.scale_x = x
        self.scale_y = x if y is None else y

    def apply_fx(self):
        """Update and apply attached surface effects."""
        for effect in list(self.image_effects):
            effect.update()
            effect.apply(self.sprite.image)

    def fx(self, effect):
        """Attach a surface effect to this animation."""
        self.image_effects.add(effect)

    def set_mode(self, mode="default"):
        """Switch to another animation mode if defined."""
        if mode in self.img_sheet:
            self.mode = mode
        else:
            print(f"Mode '{mode}' does not exist for {self.sprite.__class__}")
        self.tile_size = self.img_sheet[self.mode].height

    def rotate_center(self):
        """Rotate the sprite image around its center."""
        self.sprite.image = pygame.transform.rotate(self.sprite.image, self.angle)
        self.sprite.rect = self.sprite.image.get_rect(center=self.sprite.rect.center)


class Animator:
    """Standalone multi-mode animator that supports end-of-cycle callbacks."""

    cache = {}

    def __init__(self, img_sheet, delay=120, **kwargs):
        self.frame_x = 0
        self.delay = delay
        self.scale_x = 1
        self.scale_y = 1
        self.img_sheet = {
            name: Spritesheet(path)
            for name, path in img_sheet.items()
        }
        self.mode = "static"
        self.last_tick = pygame.time.get_ticks()
        self.image_effects = pygame.sprite.Group()
        self.callbacks = {}
        self.hide = False
        self.transforms = []

        for key, value in kwargs.items():
            setattr(self, key, value)

        self.tile_size = self.img_sheet[self.mode].height
        self.image = self.get_first_frame().convert_alpha()

    def get_first_frame(self):
        """Return the first frame of the active mode."""
        return self.img_sheet[self.mode].get_image(0, 0, self.tile_size, self.tile_size)

    def update(self):
        """Advance animation frame, run end-of-cycle callbacks, and apply transforms."""
        sheet = self.img_sheet[self.mode]
        if self.mode == "static":
            self.image = sheet.image
        else:
            current_ticks = pygame.time.get_ticks()
            if current_ticks - self.last_tick >= self.delay:
                self.frame_x += self.tile_size
                self.last_tick = current_ticks
                if self.frame_x > int(sheet.width - self.tile_size):
                    self.frame_x = 0
                    if self.mode in self.callbacks:
                        self.callbacks[self.mode]()
                image = sheet.get_image(self.frame_x, 0, self.tile_size, self.tile_size)
                if self.scale_x != 1 or self.scale_y != 1:
                    size = (
                        int(self.tile_size * self.scale_x),
                        int(self.tile_size * self.scale_y),
                    )
                    image = pygame.transform.scale(image, size)
                self.base_frame = image
            if not hasattr(self, "base_frame"):
                self.base_frame = sheet.get_image(self.frame_x, 0, self.tile_size, self.tile_size)
            self.image = self.base_frame

        for transform in self.transforms:
            self.image = transform(self.image)
        if self.image_effects:
            self.update_fx()

    def scale(self, x, y=None):
        """Set animation output scale factors."""
        self.scale_x = x
        self.scale_y = x if y is None else y

    def update_fx(self):
        """Advance all attached surface effects."""
        for effect in list(self.image_effects):
            effect.update()

    def set_callback(self, mode, callback):
        """Register a callback invoked when `mode` completes a cycle."""
        self.callbacks[mode] = callback

    def fx(self, effect):
        """Attach a surface effect."""
        self.image_effects.add(effect)

    def clear_fx(self, fx_type=None):
        """Remove all effects, or only those matching `fx_type`."""
        if fx_type is None:
            self.image_effects.empty()
            return
        for effect in list(self.image_effects):
            if isinstance(effect, fx_type):
                self.image_effects.remove(effect)

    def set_mode(self, mode="default"):
        """Switch to another mode if different from the current mode."""
        if self.mode != mode:
            if mode in self.img_sheet:
                self.mode = mode
            else:
                print(f"Mode '{mode}' does not exist for this sprite")
            self.frame_x = 0
            self.tile_size = self.img_sheet[self.mode].height
            self.base_frame = self.get_first_frame()

    def get_image(self):
        """Return current frame, copying only when image effects must be applied."""
        if not self.image_effects:
            return self.image
        img = self.image.copy()
        for effect in self.image_effects:
            effect.apply(img)
        return img


class HurtFx(Sprite):
    """Temporary red flash effect applied via multiplicative blending."""

    def __init__(self, duration=300):
        super().__init__()
        self.start = now()
        self.duration = duration

    def update(self):
        """Kill this effect once its duration elapses."""
        if now() - self.start > self.duration:
            self.kill()

    def apply(self, image):
        """Apply the fading red tint to `image` in place."""
        elapsed = now() - self.start
        brightness = min(255, max(0, round(255 * (elapsed / self.duration))))
        image.fill((255, brightness, brightness), special_flags=pygame.BLEND_MULT)


class GlowFx(Sprite):
    """Pulsing additive glow effect applied to a sprite image."""

    def __init__(self, duration=300, color=None, **kwargs):
        super().__init__()
        self.start = now()
        self.duration = duration
        self.speed = 8
        self.strength = 0.5
        self.color = color
        self.dump(kwargs)

    def update(self):
        """Kill this effect once its duration elapses."""
        if now() - self.start > self.duration:
            self.kill()

    def get_color(self):
        """Compute the additive RGB color for the current pulse phase."""
        elapsed = now() - self.start
        wave = math.sin(elapsed / 1000 * self.speed)
        if self.color:
            return colors.scale_rgb(self.color, (wave + 1) * self.strength)
        intensity = min(255, max(0, round(255 * wave)))
        return (intensity, intensity, intensity)

    def apply(self, image):
        """Apply the additive glow to `image` in place."""
        image.fill(self.get_color(), special_flags=pygame.BLEND_ADD)
