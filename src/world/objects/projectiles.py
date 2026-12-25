"""Player and enemy projectile entities."""

import math

import pygame

from src.core.config import asset, now
from src.core.physics import CollisionType
from src.graphics import BasicAnimation, LightEffect, LightSource, Sprite, colors
from src.graphics.fx import Particles


class Projectile(Sprite):
    """Base projectile traveling at constant velocity along a normalized direction."""

    collision_type = CollisionType.PLAYER_PROJECTILE

    def __init__(self, game, pos, target, **kwargs):
        self.game = game
        self.groups = (game.sprites, game.layer2)
        self.offset = 0
        self.vel = 10
        self.target_group = self.game.groups.enemies
        self.dump(kwargs)

        super().__init__(self.groups)

        self.image = pygame.image.load(asset("player/knife.png"))
        self.pos = pygame.Vector2(pos)
        direction = pygame.Vector2(target)
        self.dir = direction.normalize() if direction.length() > 0 else pygame.Vector2(1, 0)
        self.dir = self.dir.rotate(self.offset)
        angle = math.degrees(math.atan2(-target.y, target.x)) - self.offset - 135
        self.image = pygame.transform.rotate(self.image, angle)
        self.rect = self.image.get_rect(center=self.pos)

    def create_physics(self, mass, radius, vel_func=None, pos=(0, 0)):
        """Attach a sensor physics shape so projectiles trigger collision callbacks."""
        super().create_physics(mass, radius, vel_func, pos, self.collision_type)
        self.shape.sensor = True
        self.shape.collision_type = self.collision_type

    def fake_move(self, body, *args):
        """Sync the physics body to the projectile's manual position."""
        body.position = tuple(self.pos)

    def update(self):
        """Advance projectile position using frame delta time."""
        self.pos += self.dir * self.vel * self.game.dt() * 60
        self.rect.center = self.pos

    def move(self):
        """Alias advancing projectile position."""
        self.update()

    def hit(self, enemy=None):
        """Apply player weapon damage (with piercing) to `enemy` and destroy projectile."""
        if enemy is not None:
            damage, is_crit = self.game.player.stats.attack()
            pierce = self.game.player.stats.get_defense_piercing()
            enemy.take_damage(damage, pierce=pierce)
            self.game.player.combat_parts.particle(self.pos, damage, is_crit)
        self.kill()


class Fireball(Projectile):
    """Player-fired glowing fireball projectile."""

    _light_img = None

    def __init__(self, game):
        if Fireball._light_img is None:
            Fireball._light_img = pygame.image.load(asset("objects/light5.png"))
        target = game.get_mouse_pos() - pygame.Vector2(game.cam.apply(game.player).center)
        super().__init__(
            game,
            game.player.rect.center,
            target,
            groups=(game.sprites, game.layer2, game.groups.p_projectiles),
        )
        self.img_sheet = {"main": asset("player/fireball.png")}
        self.animations = BasicAnimation(self, delay=30)
        self.image = self.animations.get_first_frame()
        self.rect = self.image.get_rect(center=self.pos)
        self.particles = Particles(self.game, self.rect, tick_speed=20, size=8)
        self.particles.set_particle_kwargs(
            speed=1.2,
            shrink=0.4,
            life=100,
            color=colors.orange_red,
        )
        self.light = LightSource(game, self.rect, source_img=self._light_img, default_size=True)
        self.create_physics(5, 4, self.fake_move)

    def update(self):
        """Move fireball, sync light position, and animate."""
        super().update()
        self.light.pos = pygame.Vector2(self.rect.center)
        self.animations.update()

    def kill(self):
        """Fade trailing particles and swap active light for a short flash."""
        super().kill()
        self.particles.set_life(220)
        LightEffect(
            self.game,
            self.rect,
            source_img=self._light_img,
            default_size=True,
            lifespan=220,
        )
        self.light.kill()


class EnemyFireball(Projectile):
    """Hostile glowing fireball fired by FireBeetle and Ankheg enemies."""

    _light_img = None

    def __init__(self, game, pos, target):
        if EnemyFireball._light_img is None:
            EnemyFireball._light_img = pygame.image.load(asset("objects/light5.png"))
        super().__init__(
            game,
            pos,
            target,
            groups=(game.sprites, game.layer2, game.groups.e_projectiles),
            target_group=game.groups.players,
            collision_type=CollisionType.ENEMY_PROJECTILE,
        )
        self.img_sheet = {"main": asset("player/fireball.png")}
        self.animations = BasicAnimation(self, delay=30)
        self.image = self.animations.get_first_frame()
        self.damage = 15
        self.rect = self.image.get_rect(center=self.pos)
        self.particles = Particles(self.game, self.rect, tick_speed=20, size=8)
        self.particles.set_particle_kwargs(
            speed=1.2,
            shrink=0.4,
            life=100,
            color=colors.orange_red,
        )
        self.light = LightSource(game, self.rect, power=0.6, radius=120, color=(220, 0, 0))
        self.create_physics(5, 4, self.fake_move)

    def update(self):
        """Move fireball, sync light position, and animate."""
        super().update()
        self.light.pos = pygame.Vector2(self.rect.center)
        self.animations.update()

    def kill(self):
        """Fade trailing particles and spawn a brief death light effect."""
        super().kill()
        self.particles.set_life(220)
        LightEffect(
            self.game,
            self.rect,
            source_img=self._light_img,
            default_size=True,
            lifespan=220,
        )
        self.light.kill()

    def hit(self, target=None):
        """Deal fixed fireball damage to `target`."""
        if target is not None:
            target.take_damage(self.damage)
        self.kill()


class EnemyDart(Projectile):
    """Hostile dart projectile fired by SilverBeetle."""

    def __init__(self, game, pos, target):
        super().__init__(
            game,
            pos,
            target,
            groups=(game.sprites, game.layer2, game.groups.e_projectiles),
            target_group=game.groups.players,
            collision_type=CollisionType.ENEMY_PROJECTILE,
        )
        try:
            angle = math.degrees(math.atan2(-target.y, target.x))
        except ValueError:
            angle = 0
        self.img_sheet = {"main": asset("enemies/dart.png")}
        self.animations = BasicAnimation(self, angle=angle, delay=30)
        self.image = self.animations.get_first_frame()
        self.damage = 10
        self.rect = self.image.get_rect(center=self.pos)
        self.create_physics(5, 4, self.fake_move)

    def update(self):
        """Move dart and update animation."""
        super().update()
        self.animations.update()

    def hit(self, target=None):
        """Deal fixed dart damage to `target`."""
        if target is not None:
            target.take_damage(self.damage)
        self.kill()


class ThrowingKnife(Projectile):
    """Short-lived player throwing knife projectile."""

    def __init__(self, game):
        target = game.get_mouse_pos() - pygame.Vector2(game.cam.apply(game.player).center)
        super().__init__(
            game,
            game.player.rect.center,
            target,
            groups=(game.sprites, game.layer2, game.groups.p_projectiles),
        )
        self.img_sheet = {"main": asset("player/knife.png")}
        try:
            angle = math.degrees(math.atan2(-target.y, target.x))
        except ValueError:
            angle = 0
        self.animations = BasicAnimation(self, angle=angle - 90)
        self.image = self.animations.get_first_frame()
        self.rect = self.image.get_rect(center=self.pos)
        self.animations.rotate_center()
        self.light = LightSource(game, self.rect, power=0.4, radius=25)
        self.vel = 11
        self.create_physics(5, 4, self.fake_move)
        self.lifespan = 700
        self.created = now()

    def update(self):
        """Move knife, sync light, and expire after `lifespan` ms."""
        super().update()
        self.light.pos = pygame.Vector2(self.rect.center)
        if now() - self.created >= self.lifespan:
            self.kill()

    def kill(self):
        """Remove attached light source when killed."""
        super().kill()
        self.light.kill()


class Arrow(Projectile):
    """Player arrow/bolt projectile sharing uniform ranged travel speed."""

    _arrow_img = None

    def __init__(self, game):
        if Arrow._arrow_img is None:
            surf = pygame.Surface((26, 8), pygame.SRCALPHA)
            pygame.draw.line(surf, (150, 102, 58), (2, 4), (20, 4), 2)
            pygame.draw.polygon(surf, (215, 224, 236), [(20, 1), (26, 4), (20, 7)])
            pygame.draw.polygon(surf, (210, 82, 72), [(1, 1), (6, 4), (1, 7)])
            Arrow._arrow_img = surf
        target = game.get_mouse_pos() - pygame.Vector2(game.cam.apply(game.player).center)
        super().__init__(
            game,
            game.player.rect.center,
            target,
            groups=(game.sprites, game.layer2, game.groups.p_projectiles),
        )
        try:
            angle = math.degrees(math.atan2(-target.y, target.x))
        except ValueError:
            angle = 0
        self.image = pygame.transform.rotate(Arrow._arrow_img, angle)
        self.rect = self.image.get_rect(center=self.pos)
        self.vel = 11
        self.lifespan = 950
        self.created = now()
        self.create_physics(5, 4, self.fake_move)

    def update(self):
        """Advance arrow and expire after `lifespan` ms."""
        super().update()
        if now() - self.created >= self.lifespan:
            self.kill()
