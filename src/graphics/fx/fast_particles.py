"""Array-backed particle controllers for higher-count visual effects."""

import random

import pygame

from src.core.config import WIN_HEIGHT, now
from src.graphics import colors
from src.graphics.lighting import LightEffect
from src.graphics.sprite import Sprite


class ParticleController(Sprite):
    """Lightweight particle emitter backed by a plain list of particle records."""

    batch_size = 0
    lifespan = 100000

    def __init__(self, game):
        self.game = game
        super().__init__((game.sprites, game.groups.particle_emitters, game.layer3))
        self.particles = []
        self.position = (0, 0)
        self.start_time = now()
        self.color = colors.white

    def update(self):
        """Advance particles and expire the controller after `lifespan`."""
        if now() - self.start_time >= self.lifespan:
            self.kill()
        else:
            self.step()
            self.add_particle()

    def update_position(self, new_pos):
        """Move the emitter origin."""
        self.position = new_pos

    def step(self):
        """Update particle positions, velocities, and sizes."""
        alive = []
        for particle in self.particles:
            particle[2] *= 0.97
            particle[1] += particle[4]
            particle[0] += particle[3]
            particle[4] += 0.03
            if particle[1] < WIN_HEIGHT:
                alive.append(particle)
        self.particles = alive

    def add_particle(self):
        """Append a default particle record."""
        self.particles.append([0, 0, 0, 0, 0])

    def get_batch_size(self):
        """Return the number of currently active particles."""
        return len(self.particles)

    def draw(self, surf, transform=None):
        """Render each particle as a circle."""
        origin_x, origin_y = self.position
        for particle in self.particles:
            pygame.draw.circle(
                surf,
                self.color,
                (particle[0] + origin_x, particle[1] + origin_y),
                particle[2],
            )


class GlowParticles(ParticleController):
    """Additive glowing particles drifting outward from the emitter."""

    def __init__(self, game, **kwargs):
        super().__init__(game)
        self.position = (0, 0)
        self.particle_size = 5
        self.color = colors.white
        self.glow_brightness = 0.3
        self.speed = 3
        self.on_finish = None
        self.dump(kwargs)

    def add_particle(self):
        """Spawn a glowing particle at the emitter position."""
        x, y = self.position
        self.particles.append([
            x,
            y,
            self.particle_size,
            (random.random() - 0.5) * self.speed,
            (random.random() - 0.5) * self.speed,
            self.color,
        ])

    @staticmethod
    def glow_surface(radius, color):
        """Return a colorkeyed surface containing a filled circle halo."""
        size = max(1, int(radius * 2))
        surf = pygame.Surface((size, size))
        pygame.draw.circle(surf, color, (radius, radius), radius)
        surf.set_colorkey((0, 0, 0))
        return surf

    def draw(self, surf, transform=None):
        """Draw particle cores and additive glow halos in screen coordinates."""
        cam_transform = self.game.cam.apply_tuple
        for particle in self.particles:
            px, py, size, _, _, color = particle
            pygame.draw.circle(surf, color, cam_transform((px, py)), size)

            halo_radius = size * 2
            halo_color = (
                int(color[0] * self.glow_brightness),
                int(color[1] * self.glow_brightness),
                int(color[2] * self.glow_brightness),
            )
            surf.blit(
                self.glow_surface(halo_radius, halo_color),
                cam_transform((px - halo_radius, py - halo_radius)),
                special_flags=pygame.BLEND_RGB_ADD,
            )


class FlameParticles(GlowParticles):
    """Expanding embers that fade toward black."""

    def step(self):
        """Grow, move, and darken flame particles until expiration."""
        alive = []
        for particle in self.particles:
            particle[2] += 0.2
            particle[1] += particle[4]
            particle[0] += particle[3]
            particle[5] = colors.dark(particle[5], 1)
            particle[6] += 1
            if particle[1] < WIN_HEIGHT and particle[6] <= 100:
                alive.append(particle)
        self.particles = alive

    def add_particle(self):
        """Spawn a new flame particle."""
        self.particles.append([
            0,
            0,
            1,
            random.random() - 0.5,
            random.random() - 0.5,
            colors.peach_rose,
            3,
        ])


class SlowGlowParticles(GlowParticles):
    """Slow-rate glowing particles paired with dynamic point lights."""

    def __init__(self, game, **kwargs):
        self.last_particle = 0
        self.bright = False
        self.brightness = 0.8
        self.speed = 2
        super().__init__(game)
        self.particle_size = 5
        self.delay = 70
        self.dump(kwargs)

    def update(self):
        """Step particles, fire `on_finish` once, and spawn at `delay` intervals."""
        self.step()
        elapsed = now() - self.start_time
        if elapsed >= self.lifespan:
            if self.on_finish:
                self.on_finish()
                self.on_finish = None
            if elapsed >= self.lifespan * 2:
                self.kill()
        elif now() - self.last_particle > self.delay:
            self.add_particle()
            self.last_particle = now()

    def step(self):
        """Update positions, shrink sizes, fade colors, and sync attached lights."""
        alive = []
        for particle in self.particles:
            particle[2] = max(particle[2] - 0.01, 0)
            particle[1] += particle[4]
            particle[0] += particle[3]
            particle[5] = colors.dark(particle[5], 1)
            particle[6].power = particle[2] * 0.15
            particle[6].pos = (particle[0], particle[1])
            particle[7] += 1
            if particle[7] <= 100 and particle[2] > 0:
                alive.append(particle)
            else:
                particle[6].kill()
        self.particles = alive

    def add_particle(self):
        """Spawn a glowing particle with an attached fading LightEffect."""
        x, y = self.position
        light = LightEffect(
            self.game,
            pygame.Rect(int(x) - 5, int(y) - 5, 10, 10),
            power=self.brightness,
            radius=50,
            color=self.color,
        )
        self.particles.append([
            x,
            y,
            self.particle_size,
            (random.random() - 0.5) * self.speed,
            (random.random() - 0.5) * self.speed,
            self.color,
            light,
            0,
        ])

    def draw(self, surf, transform=None):
        """Draw particle dots and optional additive halos."""
        cam_transform = self.game.cam.apply_tuple
        for particle in self.particles:
            px, py, size, _, _, color, _, _ = particle
            pygame.draw.circle(surf, color, cam_transform((px, py)), size)

            if self.bright:
                halo_radius = size * 2
                halo_color = (
                    int(color[0] * self.glow_brightness),
                    int(color[1] * self.glow_brightness),
                    int(color[2] * self.glow_brightness),
                )
                surf.blit(
                    self.glow_surface(halo_radius, halo_color),
                    cam_transform((px - halo_radius, py - halo_radius)),
                    special_flags=pygame.BLEND_RGB_ADD,
                )

    def kill(self):
        """Release any remaining attached light effects when killed."""
        for particle in self.particles:
            particle[6].kill()
        self.particles.clear()
        super().kill()
