"""Procedural combat VFX: weapon slashes, animated weapon swings, and explosions."""

import math
import random

import pygame
from pygame import Vector2

from src.graphics import colors
from src.graphics.lighting import LightEffect
from src.graphics.sprite import Sprite


_WEAPON_SWING_SPECS = {
    "sword": {
        "arc_deg": 135.0,
        "radius": 42.0,
        "duration": 0.19,
        "slash_color": (238, 244, 255),
        "trail_color": (165, 198, 242),
        "thickness": 7,
        "scale": 0.72,
        "reverse": False,
    },
    "dagger": {
        "arc_deg": 95.0,
        "radius": 28.0,
        "duration": 0.13,
        "slash_color": (245, 248, 255),
        "trail_color": (180, 196, 220),
        "thickness": 5,
        "scale": 0.65,
        "reverse": True,
    },
    "axe": {
        "arc_deg": 165.0,
        "radius": 52.0,
        "duration": 0.34,
        "slash_color": (255, 206, 128),
        "trail_color": (232, 118, 52),
        "thickness": 10,
        "scale": 0.68,
        "reverse": False,
    },
    "mace": {
        "arc_deg": 145.0,
        "radius": 44.0,
        "duration": 0.24,
        "slash_color": (255, 236, 178),
        "trail_color": (205, 170, 110),
        "thickness": 9,
        "scale": 0.75,
        "reverse": False,
    },
    "glaive": {
        "arc_deg": 150.0,
        "radius": 84.0,
        "duration": 0.27,
        "slash_color": (196, 242, 255),
        "trail_color": (92, 182, 224),
        "thickness": 9,
        "scale": 1.85,
        "reverse": False,
    },
    "throwing_knives": {
        "arc_deg": 65.0,
        "radius": 30.0,
        "duration": 0.14,
        "slash_color": (232, 238, 248),
        "trail_color": (150, 168, 192),
        "thickness": 4,
        "scale": 0.55,
        "reverse": False,
    },
}


def _ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def weapon_style_from_item(item):
    """Map an equipped weapon item to its slash/swing animation profile key."""
    if item is None:
        return "sword"
    categories = item.get_categories()
    for key in ("glaive", "axe", "mace", "dagger", "throwing_knives", "sword"):
        if key in categories:
            return key
    return "sword"


class WeaponSlashFx(Sprite):
    """Animated crescent slash arc + pivoting weapon sprite anchored to the player."""

    def __init__(self, game, player, weapon_item, style=None):
        self.game = game
        self.player = player
        self.style = style or weapon_style_from_item(weapon_item)
        self.spec = _WEAPON_SWING_SPECS.get(self.style, _WEAPON_SWING_SPECS["sword"])
        self.groups = (game.layer3,)
        super().__init__(self.groups)

        # Anchor facing direction at swing start so the arc sweeps cleanly.
        self.base_angle = player.angle + 90.0
        self.elapsed = 0.0
        self.duration = self.spec["duration"]
        self.direction = -1.0 if self.spec["reverse"] else 1.0

        self.weapon_base = None
        renderable = getattr(weapon_item, "renderable", None)
        if renderable is not None:
            w, h = renderable.get_size()
            scale = self.spec["scale"]
            self.weapon_base = pygame.transform.scale(
                renderable,
                (max(1, int(w * scale)), max(1, int(h * scale))),
            )

        self.rect = pygame.Rect(0, 0, 1, 1)
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self._sync_rect()

    def _sync_rect(self):
        """Keep world-space bounding rect on the player so frustum culling never drops FX."""
        half = int(self.spec["radius"] + self.spec["thickness"] + 36)
        self.rect = pygame.Rect(0, 0, half * 2, half * 2)
        self.rect.center = self.player.rect.center

    def update(self):
        """Advance swing timer, track player bounds, and expire once completed."""
        self.elapsed += self.game.dt()
        self._sync_rect()
        if self.elapsed >= self.duration:
            self.kill()

    def draw(self, surface, transform=None):
        """Render tapered slash trail and rotating weapon sprite around the player."""
        progress = min(1.0, self.elapsed / max(0.001, self.duration))
        eased = _ease_out_cubic(progress)
        fade = max(0.0, 1.0 - progress * progress)

        origin = Vector2(self.player.rect.center)
        if transform is not None:
            screen_origin = Vector2(transform(pygame.Rect(origin.x, origin.y, 1, 1)).topleft)
        else:
            screen_origin = origin

        arc_deg = self.spec["arc_deg"]
        half_arc = arc_deg * 0.5
        start_deg = self.base_angle - half_arc * self.direction
        head_deg = start_deg + arc_deg * eased * self.direction
        tail_deg = start_deg + arc_deg * max(0.0, eased - 0.55) * self.direction

        radius = self.spec["radius"]
        thickness = self.spec["thickness"]
        trail_alpha = int(205 * fade)
        core_alpha = int(255 * fade)

        # Draw pixel-stepped slash crescent directly onto the target surface via alpha overlay.
        pad = int(radius + thickness + 36)
        overlay = pygame.Surface((pad * 2, pad * 2), pygame.SRCALPHA)
        center = Vector2(pad, pad)

        steps = 12
        pts = []
        for i in range(steps + 1):
            frac = i / steps
            deg = tail_deg + (head_deg - tail_deg) * frac
            rad = math.radians(deg)
            pts.append(center + Vector2(math.cos(rad), -math.sin(rad)) * radius)

        if len(pts) >= 2:
            for i in range(len(pts) - 1):
                seg_frac = (i + 1) / len(pts)
                w_outer = max(1, int(thickness * seg_frac))
                w_core = max(1, int(max(1, thickness - 4) * seg_frac))
                pygame.draw.line(
                    overlay,
                    (*self.spec["trail_color"], int(trail_alpha * seg_frac)),
                    pts[i],
                    pts[i + 1],
                    w_outer,
                )
                pygame.draw.line(
                    overlay,
                    (*self.spec["slash_color"], int(core_alpha * seg_frac)),
                    pts[i],
                    pts[i + 1],
                    w_core,
                )

        # Render pivoting weapon icon riding the leading edge of the slash.
        if self.weapon_base is not None:
            head_rad = math.radians(head_deg)
            weapon_pos = center + Vector2(math.cos(head_rad), -math.sin(head_rad)) * (radius * 0.72)
            # Item icons point up-right (~45 deg); align blade along swing direction.
            rot_img = pygame.transform.rotate(self.weapon_base, head_deg - 45.0)
            rot_img.set_alpha(int(240 * max(0.25, fade)))
            overlay.blit(rot_img, rot_img.get_rect(center=(int(weapon_pos.x), int(weapon_pos.y))))

        surface.blit(overlay, (int(screen_origin.x - pad), int(screen_origin.y - pad)))


class ExplosionFx(Sprite):
    """Multi-layered pixel explosion with expanding shockwave, embers, and blast scorch."""

    def __init__(self, game, pos, radius=72.0, particle_count=24):
        self.game = game
        self.origin = Vector2(pos)
        self.max_radius = float(radius)
        self.elapsed = 0.0
        self.duration = 0.42
        self.groups = (game.layer3,)
        super().__init__(self.groups)

        # Stamp a subtle scorched blast decal onto the cavern floor.
        self._stamp_scorch()

        # Spawn a brief warm flash light on the lighting engine.
        light_rect = pygame.Rect(0, 0, int(radius * 2), int(radius * 2))
        light_rect.center = (int(self.origin.x), int(self.origin.y))
        LightEffect(
            game,
            light_rect,
            radius=int(radius * 2.8),
            power=0.95,
            color=colors.orange_red,
            lifespan=280,
        )

        # Initialize radial pixel embers & smoke puffs.
        self.sparks = []
        palette = [
            (255, 246, 178),
            (255, 192, 68),
            (238, 108, 38),
            (182, 56, 36),
            (72, 64, 68),
        ]
        for _ in range(particle_count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(95.0, 290.0)
            size = random.choice((3, 4, 5, 6))
            color = random.choice(palette)
            life = random.uniform(0.22, self.duration)
            self.sparks.append(
                [
                    Vector2(self.origin),
                    Vector2(math.cos(angle) * speed, math.sin(angle) * speed),
                    size,
                    color,
                    life,
                ]
            )

        pad = int(self.max_radius * 1.8)
        self.rect = pygame.Rect(0, 0, pad * 2, pad * 2)
        self.rect.center = (int(self.origin.x), int(self.origin.y))
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)

    def _stamp_scorch(self):
        room = getattr(getattr(self.game, "map", None), "floor", None)
        room = getattr(room, "room", None)
        if room is None or not hasattr(room, "blit"):
            return
        size = int(self.max_radius * 1.4)
        scorch = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        pygame.draw.circle(scorch, (14, 12, 14, 125), center, int(size * 0.44))
        pygame.draw.circle(scorch, (24, 18, 16, 165), center, int(size * 0.28))
        for _ in range(10):
            ang = random.uniform(0, math.tau)
            dist = random.uniform(size * 0.18, size * 0.46)
            px = int(center[0] + math.cos(ang) * dist)
            py = int(center[1] + math.sin(ang) * dist)
            pygame.draw.circle(scorch, (18, 14, 14, 140), (px, py), random.randint(2, 4))
        room.blit(scorch, self.origin, center=True)

    def update(self):
        """Advance shockwave timer and spark trajectories using clamped delta time."""
        dt = self.game.dt()
        self.elapsed += dt
        drag = 0.08 ** dt
        for spark in self.sparks:
            spark[0] += spark[1] * dt
            spark[1] *= drag
        if self.elapsed >= self.duration:
            self.kill()

    def draw(self, surface, transform=None):
        """Draw expanding blast ring, core flash, and shrinking pixel embers."""
        progress = min(1.0, self.elapsed / max(0.001, self.duration))
        eased = _ease_out_cubic(progress)
        fade = max(0.0, 1.0 - progress)

        if transform is not None:
            cam_x, cam_y = self.game.cam.camera.topleft
        else:
            cam_x, cam_y = 0, 0

        sx = int(self.origin.x + cam_x)
        sy = int(self.origin.y + cam_y)
        pad = int(self.max_radius * 1.8)
        overlay = pygame.Surface((pad * 2, pad * 2), pygame.SRCALPHA)
        center = (pad, pad)

        # Expanding shockwave ring
        ring_r = max(2, int(self.max_radius * eased))
        ring_w = max(1, int(8 * fade))
        pygame.draw.circle(overlay, (255, 198, 92, int(220 * fade)), center, ring_r, ring_w)

        # Bright inner flash fading quickly
        if progress < 0.45:
            core_t = 1.0 - progress / 0.45
            core_r = max(2, int(self.max_radius * 0.48 * (1.0 - core_t * 0.35)))
            pygame.draw.circle(overlay, (255, 244, 190, int(235 * core_t)), center, core_r)

        surface.blit(overlay, (sx - pad, sy - pad))

        # Pixel embers drawn directly as crisp squares
        for pos, _vel, size, color, life in self.sparks:
            if self.elapsed >= life:
                continue
            sp_fade = max(0.0, 1.0 - self.elapsed / life)
            draw_size = max(1, int(size * sp_fade))
            px = int(pos.x + cam_x - draw_size / 2)
            py = int(pos.y + cam_y - draw_size / 2)
            pygame.draw.rect(surface, color, (px, py, draw_size, draw_size))
