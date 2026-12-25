"""Sprite-based particle emitters (dust trails and floating combat numbers)."""

import random

import pygame

from src.core.config import fonts
from src.graphics import colors
from src.graphics.sprite import Sprite


class Particle(Sprite):
    """Single shrinking circular particle."""

    def __init__(self, game, direction, pos, kwargs):
        self.game = game
        self.groups = game.layer1
        self.speed = 2.5
        self.drag = 1.0
        self.shrink = 0.2
        self.life = 600
        self.color_variation = 100
        self.color = colors.red
        self.size = (10, 10)
        self.direction = direction
        self.pos = pos

        self.dump(kwargs)
        super().__init__(self.groups)

        self.init = pygame.time.get_ticks()
        self.rect = pygame.Rect(0, 0, self.size[0], self.size[1])
        self.radius = self.size[0]
        self.rect.center = (self.pos.x, self.pos.y)
        self.render()

    def render(self):
        """Draw the particle circle onto its surface."""
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        varied_color = colors.dark(self.color, random.randint(0, self.color_variation))
        pygame.draw.circle(
            self.image,
            varied_color,
            (self.rect.width / 2, self.rect.height / 2),
            max(0, self.radius / 2),
        )

    def update(self):
        """Move, shrink, re-render, and expire the particle."""
        dt2 = self.game.dt2()
        self.pos += self.direction * self.speed * dt2
        self.speed *= self.drag ** dt2
        self.rect.center = (self.pos.x, self.pos.y)
        self.radius -= self.shrink * dt2
        self.render()
        if pygame.time.get_ticks() - self.init >= self.life:
            self.kill()


class NumParticle(Particle):
    """Floating damage or healing number particle."""

    def __init__(self, game, direction, pos, kwargs):
        self.num = 0
        self.font = fonts["effect2"]
        super().__init__(game, direction, pos, kwargs)
        self.drag = 0.90
        self.shrink = 0

    def render(self):
        """Render the numeric value onto the particle surface."""
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        rendered = self.font.render(str(self.num), self.game.antialiasing, self.color)
        self.image.blit(rendered, (0, 0))

    def update(self):
        """Drift with drag and expire once lifetime completes."""
        dt2 = self.game.dt2()
        self.pos += self.direction * self.speed * dt2
        self.speed *= self.drag ** dt2
        self.rect.center = (self.pos.x, self.pos.y)
        self.render()
        if pygame.time.get_ticks() - self.init >= self.life:
            self.kill()


class Particles(Sprite):
    """Emits sprite-based particles anchored to an entity or rect."""

    def __init__(self, game, entity, **kwargs):
        self.game = game
        self.groups = game.sprites
        self.size = 12
        self.tick_speed = 40
        self.life_span = False
        self.hide = False
        self.particle_kwargs = {}
        self.particle_type = Particle
        self.dir_range = (0, 360)

        self.dump(kwargs)
        super().__init__(self.groups)

        self.last_particle = 0
        self.entity_rect = getattr(entity, "rect", entity)
        self.init = pygame.time.get_ticks()
        self.particles = pygame.sprite.Group()

    def update(self):
        """Spawn new particles, update active ones, and honor lifespan."""
        if not self.hide:
            self.add_particles()
        self.particles.update()
        if self.life_span and pygame.time.get_ticks() - self.init >= self.life_span:
            self.end()

    def set_life(self, duration_ms):
        """Start a countdown after which this emitter terminates."""
        self.life_span = duration_ms
        self.init = pygame.time.get_ticks()

    def add_particles(self):
        """Spawn a particle if under capacity and past spawn cooldown."""
        current_ticks = pygame.time.get_ticks()
        if (
            len(self.particles) < self.size
            and current_ticks - self.last_particle >= self.tick_speed
        ):
            direction = pygame.Vector2(1, 0).rotate(random.randint(*self.dir_range))
            particle = self.particle_type(
                self.game,
                direction,
                pygame.Vector2(self.entity_rect.center),
                self.particle_kwargs,
            )
            self.particles.add(particle)
            self.last_particle = current_ticks

    def set_particle_kwargs(self, **kwargs):
        """Replace keyword arguments forwarded to spawned particles."""
        self.particle_kwargs = dict(kwargs)

    def end(self):
        """Kill the emitter and all owned particles."""
        self.kill()

    def kill(self):
        """Clean up every child particle sprite before removing the emitter."""
        for particle in list(self.particles):
            particle.kill()
        super().kill()


class PlayerParticles(Particles):
    """Footstep dust emitter active while the player is moving."""

    def __init__(self, game, entity):
        self.entity = entity
        super().__init__(game, entity, size=6, dir_range=(140, 220), tick_speed=80)
        self.set_particle_kwargs(
            color=colors.rgba(colors.grey, 220),
            speed=0,
            size=(15, 15),
            shrink=0.5,
            life=200,
        )
        self.step = 90

    def update(self):
        """Track the player's current rect before updating particles."""
        self.entity_rect = self.entity.rect
        super().update()

    def add_particles(self):
        """Spawn alternating footstep dust puffs behind the moving player."""
        current_ticks = pygame.time.get_ticks()
        if (
            len(self.particles) < self.size
            and current_ticks - self.last_particle >= self.tick_speed
            and self.entity.body.velocity.length > 1
        ):
            direction = pygame.Vector2(self.entity.body.velocity).normalize()
            pos = pygame.Vector2(self.entity_rect.center) + direction.rotate(self.step) * 10
            self.step *= -1
            direction.rotate_ip(random.randint(*self.dir_range))
            self.particles.add(
                self.particle_type(self.game, direction, pos, self.particle_kwargs)
            )
            self.last_particle = current_ticks


class CombatParticles(Particles):
    """Spawns floating damage and healing numbers on demand."""

    def __init__(self, game, entity):
        self.entity = entity
        super().__init__(
            game,
            entity,
            dir_range=(140, 220),
            tick_speed=80,
            particle_type=NumParticle,
        )
        self.part_color = colors.rgba(colors.white, 150)
        self.crit_color = colors.yellow
        self.set_particle_kwargs(
            color=self.part_color,
            speed=2,
            size=(40, 40),
            shrink=0.3,
            life=600,
            groups=game.layer2,
        )
        self.step = 90

    def update(self):
        """Track the owner rect and update live number particles."""
        self.entity_rect = self.entity.rect
        self.particles.update()

    def particle(self, pos, num=0, crit=False):
        """Spawn a single floating number particle at `pos`."""
        kwargs = self.particle_kwargs.copy()
        kwargs["num"] = num
        kwargs["color"] = self.crit_color if crit else self.part_color
        direction = pygame.Vector2(1, 0).rotate(random.randint(*self.dir_range))
        self.particles.add(self.particle_type(self.game, direction, pos, kwargs))
