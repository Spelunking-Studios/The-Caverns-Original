"""Segmented Beetle enemy driven by pymunk pin joints and IK legs."""

import random

import pygame
from pygame import Vector2 as Vec

from src.core.config import asset, now
from src.core.physics import Chain
from src.graphics import Animator, GlowFx, HurtFx, LightSource, colors
from src.graphics.fx import SlowGlowParticles
from src.util import distance, distance_squared, print_stats
from src.world.spawning import get_random_zone_position

from .enemy import SimpleEnemy
from .leg import Leg


class Beetle(SimpleEnemy):
    """Multi-segment crawling beetle with inverse-kinematics legs."""

    challenge_rating = 1
    drops_gold_pickup = True
    splatter_asset = "enemies/splat_blue.png"
    _splatter_cache = {}

    def __init__(self, game, obj_t):
        super().__init__(game, obj_t)

        self.state = "searching"
        self.last_attack = 0
        self.make_mask = False
        self.mask_buffer_time = 4
        self.pause = 0
        self.collision_radius = 14
        self.alert_radius = 400
        self.set_stats()
        if self.game.hard_mode:
            self.upgrade_stats()
        self.make_legs()
        self.make_body()

        self.splat_radius = 150
        self.splat_power = 0.7
        self.wander_destination = None
        self.image = pygame.Surface((64, 64))

    @classmethod
    def get_splatter_image(cls):
        """Load, normalize to crisp 2x pixel scale (56x56), and cache the splatter surface."""
        if cls.splatter_asset not in cls._splatter_cache:
            raw = pygame.image.load(asset(cls.splatter_asset))
            if pygame.display.get_surface() is not None:
                raw = raw.convert_alpha()
            # Normalize mismatched 96x96 / 128x128 assets to fine 2x art pixels.
            native = pygame.transform.smoothscale(raw, (28, 28))
            crisp = pygame.transform.scale(native, (56, 56))
            crisp.set_alpha(205)
            cls._splatter_cache[cls.splatter_asset] = crisp
        return cls._splatter_cache[cls.splatter_asset]

    def start(self):
        """Pick an initial wander target before the first gameplay frame."""
        if self.wander_destination is None:
            self.get_wander_destination(False)

    @print_stats
    def set_stats(self):
        """Configure base beetle stats (range values are squared distances)."""
        self.health = 60
        self.vel = Vec(2, 0)
        self.speed = 1700
        self.rot_speed = 0.03
        self.damage = 4
        self.attack_range = 2000
        self.alert_radius = 200
        self.attack_delay = 400
        self.debug_render = []

    def upgrade_stats(self, multiplier=1.5):
        """Scale beetle stats up for hard mode."""
        self.health *= multiplier
        self.speed *= multiplier
        self.attack_range *= multiplier
        self.alert_radius *= multiplier
        self.attack_delay /= multiplier

    def make_body(self):
        """Construct the physics chain and segment animators."""
        self.angle = -135
        self.chain = Chain(
            self.game,
            self,
            3,
            (self.obj_t.x, self.obj_t.y),
            8.4,
            12,
            self.head_movement,
        )
        self.chain.pos = self.pos
        self.last_ouch = 0
        self.particles = None

        names = ["head", "body", "butt"]
        self.images_idle = [
            pygame.image.load(asset(f"enemies/beetle/beetle_{name}.png"))
            for name in names
        ]
        self.images_attack = pygame.image.load(asset("enemies/beetle/beetle_head_attack.png"))
        self.animations = [
            Animator({"static": self.images_idle[0], "attack": self.images_attack}, 30),
            Animator({"static": self.images_idle[1]}),
            Animator({"static": self.images_idle[2]}),
        ]
        self.animations[0].set_callback("attack", self.deal_damage)
        self.rect = pygame.Rect(0, 0, 20, 20)

    def make_legs(self):
        """Instantiate six IK legs attached along the body segments."""
        self.leg_mounts = [0 for _ in range(6)]
        self.feet = [0 for _ in range(6)]
        self.feet_dist_x = 1
        self.feet_dist_y = 11
        self.legs = [Leg(11) if i % 2 else Leg(-11) for i in range(6)]
        for leg in self.legs:
            leg.color = colors.pale_cyan
            leg.speed = self.speed / 300
        self.offset = Vec(-15, 0)
        self.phase_offset = 15
        self.phases = [True, False, False, True, True, False]
        self.travel = 2.2

    def update(self):
        """Update physics chain angles, AI state, and (when visible) IK legs/animators."""
        super().update()
        self.chain.update()
        self.get_state()

        # Keep head position mirrored in self.rect so culling/queries never stick at (0, 0).
        head_pos = self.chain.points[0]
        if not self.rect.collidepoint(head_pos):
            self.rect.center = (int(head_pos.x), int(head_pos.y))

        # Deal contact damage if the player bumps into any body/head segment.
        player_center = Vec(self.game.player.rect.center)
        contact_sq = (self.collision_radius + 16) ** 2
        if any(player_center.distance_squared_to(pt) <= contact_sq for pt in self.chain.points):
            SimpleEnemy.deal_damage(self)

        # Skip expensive IK leg & animator updates for beetles well off-screen.
        cam_x, cam_y = self.game.cam.camera.topleft
        screen_x = head_pos.x + cam_x
        screen_y = head_pos.y + cam_y
        if (
            -240 <= screen_x <= self.game.width() + 240
            and -240 <= screen_y <= self.game.height() + 240
        ):
            self.update_legs()
            for animator in self.animations:
                animator.update()

    def get_state(self):
        """Transition between searching, aggro, and attack states."""
        pos = self.chain.balls[0].body.position
        match self.state:
            case "aggro":
                if not self.particles:
                    self.particles = SlowGlowParticles(
                        self.game,
                        color=colors.pale_cyan,
                        lifespan=800,
                    )
                    self.particles.on_finish = self.alert_others
                self.particles.position = pos
                if distance_squared(pos, self.game.player.body.position) > 1000000:
                    self.state = "searching"
                    for animator in self.animations:
                        animator.clear_fx()
                if distance_squared(pos, self.game.player.rect.center) < self.attack_range:
                    self.state = "attack"
            case "searching":
                if distance_squared(pos, self.game.player.body.position) < 20000:
                    self.aggravate()
                if (
                    self.pause <= 0
                    and self.wander_destination is not None
                    and distance_squared(pos, self.wander_destination) < 2400
                ):
                    self.pause = 60
                    self.get_wander_destination()
                self.pause -= 1
            case "attack":
                if now() - self.last_attack > self.attack_delay:
                    self.animations[0].set_mode("attack")
                else:
                    self.animations[0].set_mode("static")

    def get_wander_destination(self, close=True):
        """Select a new wander point inside spawn zones."""
        self.wander_destination = get_random_zone_position(self.game)
        if close:
            pos = self.chain.balls[0].body.position
            for _ in range(10):
                if distance(self.wander_destination, pos) <= 300:
                    break
                self.wander_destination = get_random_zone_position(self.game)

    def head_movement(self, body, gravity, damping, dt):
        """Pymunk velocity callback driving the head segment."""
        pos = body.position
        match self.state:
            case "aggro":
                old_vel = Vec(body.velocity)
                to_player = self.game.player.rect.center - Vec(pos)
                if to_player.length() > 0:
                    desired = to_player.normalize() * self.speed
                    vel = old_vel.lerp(desired, self.rot_speed)
                    if vel.length() > 0:
                        vel.scale_to_length(min(vel.length(), self.speed * dt * 1000))
                        self.angle = vel.as_polar()[1]
                        body.velocity = tuple(vel)
            case "searching":
                if (
                    self.wander_destination is not None
                    and distance(pos, self.wander_destination) > 50
                ):
                    vel = (Vec(self.wander_destination) - Vec(pos)).normalize()
                    old_angle_vec = Vec(1, 0).rotate(self.angle)
                    self.angle = old_angle_vec.lerp(vel, 0.15).as_polar()[1]
                    body.velocity = tuple(vel * self.speed * dt * 2)
            case "attack":
                if distance_squared(pos, self.game.player.rect.center) > self.attack_range:
                    self.state = "aggro"
                    self.animations[0].set_mode("static")
                    self.animations[0].frame_x = 0

    def update_legs(self):
        """Compute mount and desired foot targets for each pair of legs."""
        leg_index = 0
        for seg_idx, point in enumerate(self.chain.points):
            center = Vec(point)
            angle = self.angle if leg_index == 0 else self.chain.chain_angles[seg_idx] + 180
            forward = Vec(1, 0).rotate(angle) * 10

            for rotation in (-90, 90):
                side = forward.rotate(rotation)
                leg_mount = center + side
                foot = center + side * self.travel + forward * self.travel * 0.5
                phase = self.phase_offset if self.phases[leg_index] else 1
                self.legs[leg_index].update(leg_mount, foot, forward, phase)
                self.leg_mounts[leg_index] = leg_mount
                self.feet[leg_index] = foot
                leg_index += 1

    def glow(self):
        """Attach a pulsing glow effect to all segment animators."""
        for animator in self.animations:
            animator.fx(GlowFx(2000000000, colors.pale_cyan, strength=0.15, speed=16))

    def alert_others(self):
        """Aggro nearby enemies within `alert_radius`."""
        nearby = self.game.groups.get_proximity_sprites(
            self,
            self.alert_radius,
            groups=[self.game.groups.enemies],
        )
        for enemy in nearby:
            enemy.state = "aggro"

    def deal_damage(self):
        """Strike the player if still within attack range."""
        pos = self.chain.balls[0].body.position
        if distance_squared(pos, self.game.player.body.position) < self.attack_range:
            super().deal_damage()
            self.last_attack = now()
            self.animations[0].frame_x = 0

    def get_colliders(self, collider_type="circle"):
        """Return chain colliders."""
        return self.chain.get_colliders(collider_type)

    def draw(self, surf, transform=None):
        """Render legs and rotated body segments, then refresh collision mask surface."""
        chain_points = self.chain.points
        cam_x, cam_y = self.game.cam.camera.topleft
        sx = chain_points[0].x + cam_x
        sy = chain_points[0].y + cam_y
        if sx < -200 or sx > self.game.width() + 200 or sy < -200 or sy > self.game.height() + 200:
            return

        for leg in self.legs:
            leg.draw(surf, transform)

        rects = []
        for i, animator in enumerate(self.animations):
            if animator.hide:
                continue
            angle = -self.chain.chain_angles[i] + 90 if i > 0 else -self.angle - 90
            image = pygame.transform.rotate(animator.get_image(), angle)
            rect = image.get_rect(center=chain_points[i])
            surf.blit(image, transform(rect))
            rects.append(rect)

        if not rects:
            return

        min_x = min(rect.x for rect in rects)
        min_y = min(rect.y for rect in rects)
        max_x = max(rect.right for rect in rects)
        max_y = max(rect.bottom for rect in rects)
        size = (max_x - min_x, max_y - min_y)
        self.rect = pygame.Rect(min_x, min_y, size[0], size[1])
        self.image = pygame.Surface(size)
        self.image.set_colorkey((0, 0, 0))

        for rect in rects:
            center_x = rect.centerx - min_x
            center_y = rect.centery - min_y
            pygame.draw.circle(
                self.image,
                colors.white,
                (center_x, center_y),
                self.collision_radius,
            )

    def aggravate(self):
        """Enter aggro state if not already aggroed."""
        if self.state != "aggro":
            self.state = "aggro"

    def take_damage(self, dmg, pierce=0):
        """Flash red, take damage, and aggro onto the player."""
        super().take_damage(dmg, pierce=pierce)
        for animator in self.animations:
            animator.fx(HurtFx())
        self.aggravate()

    def take_knockback(self, player):
        """Apply knockback impulse along the vector away from the player."""
        head = self.chain.balls[0].body
        diff = Vec(head.position) - Vec(player.body.position)
        self.debug_render = [head.position, player.body.position]
        if diff.length() > 0:
            weight = getattr(player.slot1, "_weight", 10)
            diff.scale_to_length(head.mass * 20 * weight)
            for ball in self.chain.balls:
                ball.body.apply_impulse_at_local_point(tuple(diff), (0, 0))

    def splat(self, light=True):
        """Stamp a rotated, normalized death splatter onto the room floor."""
        base = self.get_splatter_image()
        angle = random.uniform(0.0, 360.0)
        scale = random.uniform(0.85, 1.15)
        stamp = pygame.transform.rotozoom(base, angle, scale)
        stamp.set_alpha(205)
        self.game.map.floor.room.blit(stamp, self.rect.center, True)
        if light:
            LightSource(self.game, self.rect, radius=self.splat_radius, power=self.splat_power)

    def death(self):
        """Spawn death splatter before awarding points and removing the beetle."""
        self.splat()
        super().death()

    def kill(self):
        """Remove physics chain and particle emitter when killed."""
        super().kill()
        self.chain.kill()
        if self.particles:
            self.particles.kill()
