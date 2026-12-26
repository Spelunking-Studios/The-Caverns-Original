"""Player entity and optional joystick cursor controller."""

import math

import pygame
import pymunk
from pygame import Vector2

from src import items
from src.core import balance, config
from src.core import input as game_input
from src.core.config import asset, now
from src.core.physics import CollisionType, PLAYER_GROUP
from src.entities.stats import PlayerStats
from src.graphics import HurtFx, LightSource, PlayerAnimation, Sprite, colors
from src.graphics.fx import CombatParticles, PlayerParticles, WeaponSlashFx
from src.items.inventory import Inventory
from src.world.objects import Chest, Shield, Wall


class Cursor:
    """Virtual aiming cursor driven by the right analog stick."""

    def __init__(self, game, xy=(500, 1)):
        self.game = game
        self.pos = Vector2(xy)
        self.speed = 25
        self.size = Vector2(6, 6)

    def update(self):
        """Move the virtual cursor based on joystick right-stick axes."""
        joy = game_input.get_primary_joystick()
        if joy is None:
            return
        axis_x = joy.get_axis(2)
        axis_y = joy.get_axis(3)
        dt = self.game.dt()
        if abs(axis_x) > 0.5:
            self.pos.x += self.speed * axis_x * dt
        if abs(axis_y) > 0.5:
            self.pos.y += self.speed * axis_y * dt

        self.pos.x = max(0, min(self.pos.x, config.WIN_WIDTH - self.size.x))
        self.pos.y = max(0, min(self.pos.y, config.WIN_HEIGHT - self.size.y))


class Player(Sprite):
    """The player-controlled character sprite."""

    def __init__(
        self,
        game,
        saved_inventory=None,
        equipped_weapon=None,
        equipped_offhand=None,
        **kwargs,
    ):
        self.game = game
        self.hit_cooldown = 200
        self.damage = 10
        self.room_bound = True
        self.img_sheet = {
            "default": asset("player", "player.png"),
            "run": asset("player", "player_running.png"),
            "hit": asset("player", "player_hitting.png"),
            "hit_mask": asset("player", "player_hitting_mask.png"),
            "hit_dagger": asset("player", "player_hitting_dagger.png"),
            "hit_mask_dagger": asset("player", "player_hitting_dagger_mask.png"),
        }
        self.width = 42
        self.height = 42
        self.health_accumulator = 0
        self.inventory = Inventory()
        self._init_loadout(saved_inventory, equipped_weapon, equipped_offhand)

        self.groups = [game.sprites, game.layer2, game.groups.players]
        super().__init__(self.groups)

        self.load_animations()
        self.image = self.animations.get_first_frame()
        self.img_src = self.image.copy()
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.move_rect = self.rect.copy()
        self.stats = PlayerStats(self)

        self.last_hit = 0
        self.last_attack = 0
        self.using_stamina = False
        self.interacted = False
        self.heal_delay = 3
        self.light_size = 1000
        self.darkened_size = 500
        self.dark_recovery_speed = 3
        self.mask = pygame.mask.from_surface(self.image, True)
        self.mask_state = "hit_mask"
        self.angle = 0
        self.spin_speed = 0
        self.light_scale = Vector2(500, 500)
        self.light_scale.scale_to_length(self.light_size)

        self.particle_fx = PlayerParticles(self.game, self)
        self.combat_parts = CombatParticles(game, self)
        self.health_parts = CombatParticles(game, self)
        self.health_parts.part_color = colors.green

        self.attack_state = None
        self.last_action = 1
        self.aiming = False
        self._prev_action1 = False
        self.light = None
        self.shield = None

        if game_input.joystick_enabled:
            self.cursor = Cursor(game)

        self.dump(kwargs)

        self.create_physics(
            self.stats.strength * 10,
            self.width * 0.4,
            self.player_movement,
            (0, 0),
            CollisionType.PLAYER,
        )
        self.shape.filter = pymunk.ShapeFilter(group=PLAYER_GROUP)

        for item_id in self.inventory.get_items():
            item = self.inventory.get_item(item_id)
            if item.stats.get("equipped", False):
                item.equip(game)

    def _init_loadout(self, saved_inventory, equipped_weapon, equipped_offhand=None):
        """Populate inventory and initial equipped slots."""
        if config.DEBUG and config.DebugState.all_items:
            sword = items.Sword()
            for weapon in (
                sword,
                items.GreatSword(),
                items.Dagger(),
                items.Axe(),
                items.Mace(),
                items.ThrowingKnives(),
            ):
                self.inventory.add_item(weapon)
            self.slot1 = sword
            self.slot2 = items.Shield()
            self.inventory.add_item(self.slot2)
            return

        if config.DEBUG and config.DebugState.default_inventory:
            saved_inventory = None

        if saved_inventory is None:
            self.slot1 = items.Dagger()
            self.inventory.add_item(self.slot1)
            self.slot2 = None
        else:
            self.inventory.deserialize(saved_inventory)
            self.slot1 = (
                self.inventory.get_item(equipped_weapon)
                if equipped_weapon
                else items.Dagger()
            )
            self.slot2 = (
                self.inventory.get_item(equipped_offhand)
                if equipped_offhand
                else None
            )

    def start(self):
        """Initialize objects that depend on the room being loaded."""
        self.light = LightSource(self.game, self.rect.copy())
        self.shield = Shield(self.game)

    def load_animations(self):
        """Construct the player's animation controller."""
        self.animations = PlayerAnimation(self)

    def player_movement(self, body, gravity, damping, dt):
        """Pymunk velocity callback translating movement input into velocity."""
        speed = self.stats.speed * 75
        if self.aiming:
            # Aimed weapons ("aiming"/"knocking" condition) slow movement while drawing.
            speed *= 0.45
        damping = 0.85
        vx, vy = 0, 0

        self.using_stamina = False
        if self.stats.stamina > 1 and game_input.check_key("sprint"):
            speed *= self.stats.sprint_multiplier
            self.stats._stamina = max(0.0, self.stats._stamina - 12.0 * dt)
            self.using_stamina = True
        if game_input.check_key("up"):
            vy -= 1
        if game_input.check_key("down"):
            vy += 1
        if game_input.check_key("left"):
            vx -= 1
        if game_input.check_key("right"):
            vx += 1

        if (vx, vy) != (0, 0):
            velocity = pymunk.Vec2d(vx, vy).normalized() * speed * dt
            body.velocity += velocity
            if not self.animations.mode.startswith("hit"):
                self.animations.set_mode("run")

        body.velocity *= damping

    def update(self):
        """Regenerate stamina, drain Hearth light, aim, act, animate, and check hits."""
        dt = self.game.dt()
        if not self.using_stamina and self.stats.stamina < self.stats.stamina_max:
            regen = dt * 0.1 * (self.stats.stamina_max * 2 - self.stats.stamina)
            self.stats._stamina = min(self.stats.stamina_max, self.stats._stamina + regen)

        character = getattr(self.game, "character", None)
        drain_rate = (
            character.hearth_drain_rate()
            if character is not None
            else balance.HEARTH_DRAIN_PER_SECOND
        )
        test_mode = getattr(self.game, "test_mode", None)
        if (
            not getattr(self.game, "pause", False)
            and not getattr(self.game, "in_inventory", False)
            and not (test_mode is not None and test_mode.god_mode)
        ):
            self.stats.drain_hearth(drain_rate * dt)

        self.set_angle()
        self.check_actions()
        self.animations.update()
        self.weapon_collisions()
        self.rect.center = self.body.position
        if self.light is not None:
            self.light.pos = self.rect.center
            hearth_ratio = self.stats.hearth / max(1, self.stats.hearth_max)
            # Keep the HUD bar linear while dimming light sharply below 25% Hearth.
            light_factor = balance.hearth_light_factor(hearth_ratio)
            target_radius = (
                balance.MIN_LIGHT_RADIUS
                + (balance.MAX_LIGHT_RADIUS - balance.MIN_LIGHT_RADIUS) * light_factor
                + self.stats.vision_bonus
            )
            target_power = (
                balance.MIN_LIGHT_POWER
                + (balance.MAX_LIGHT_POWER - balance.MIN_LIGHT_POWER) * light_factor
            )
            self.light.radius = target_radius
            self.light.power = target_power
            self.light.point_light.radius = target_radius
        if game_input.joystick_enabled and hasattr(self, "cursor"):
            self.cursor.update()

        self.particle_fx.update()

    def get_attack_damage(self):
        """Return the base attack damage stat of slot 1."""
        return self.slot1.stats["attack"]["damage"]

    def get_attack_cooldown(self):
        """Return the attack cooldown stat of slot 1."""
        return self.slot1.stats["attack"]["cooldown"]

    def use_stamina(self, value=5):
        """Deduct stamina points."""
        self.stats._stamina = max(0, self.stats._stamina - value)

    def has_stamina(self, value=0):
        """Return True if current stamina exceeds `value`."""
        return self.stats.stamina > value

    def check_actions(self):
        """Trigger equipped slot actions based on mouse or joystick buttons."""
        action1 = False
        action2 = False

        if game_input.joystick_enabled:
            joy = game_input.get_primary_joystick()
            if joy is not None:
                action1 = joy.get_axis(5) > 0
                action2 = joy.get_axis(4) > 0
        else:
            pressed = pygame.mouse.get_pressed()
            action1 = pressed[0]
            action2 = pressed[2]

        if self.slot1 is not None and self.slot1.stats.get("attack", {}).get("_aimed"):
            # Aimed weapons (Bow / Crossbow) slow movement while held and fire on release.
            if action1:
                self.aiming = True
                self.last_action = 1
            elif self._prev_action1:
                self.aiming = False
                self.last_action = 1
                self.slot1.action(self)
        else:
            self.aiming = False
            if action1 and self.slot1:
                self.last_action = 1
                self.slot1.action(self)
        self._prev_action1 = action1

        if action2 and self.slot2:
            self.last_action = 2
            self.slot2.action(self)
            if "shield" in self.slot2.get_categories():
                props = self.slot2.stats.get("properties", {})
                drain = props.get("drain_per_sec", 2.0) * self.game.dt()
                if self.has_stamina(drain):
                    self.use_stamina(drain)
                elif hasattr(self.slot2, "unaction"):
                    self.slot2.unaction(self)
        elif self.slot2 and hasattr(self.slot2, "unaction"):
            self.slot2.unaction(self)

    def weapon_collisions(self):
        """Start melee swing animations and resolve hits against nearby sprites."""
        if self.attack_state == "attack" and self.slot1 is not None:
            drain = self.slot1.get_drain()
            if self.has_stamina(drain):
                if "dagger" in self.slot1.get_categories():
                    self.animations.set_mode("hit_dagger", 30)
                    self.mask_state = "hit_mask_dagger"
                else:
                    self.animations.set_mode("hit", 30)
                    self.mask_state = "hit_mask"
                self.attack_state = None
                WeaponSlashFx(self.game, self, self.slot1)
                self.game.mixer.play_fx("swing")
                self.use_stamina(drain)

        if not self.animations.mode.startswith("hit"):
            self.interacted = False
            return

        if not self.interacted:
            interactables = self.game.groups.get_proximity_sprites(
                self,
                200,
                groups=[self.game.groups.interactable],
            )
            for entity in interactables:
                if hasattr(entity, "image") and pygame.sprite.collide_mask(self, entity):
                    entity.interact()
                    self.interacted = True

        nearby_enemies = self.game.groups.get_proximity_sprites(
            self,
            600,
            groups=[self.game.groups.enemies],
        )
        current_ticks = pygame.time.get_ticks()
        pierce = self.stats.get_defense_piercing(self.slot1)
        reach = (
            self.slot1.stats.get("attack", {}).get("_reach", 1.0)
            if self.slot1 is not None
            else 1.0
        )
        # Extended-reach weapons (e.g., Glaive) check a forward cone past the base hit mask.
        forward_dir = None
        if reach > 1.0:
            rad = math.radians(self.angle + 90)
            forward_dir = Vector2(math.cos(rad), -math.sin(rad))
            reach_dist = 52 * reach

        for enemy in nearby_enemies:
            if not hasattr(enemy, "image") or current_ticks - enemy.last_hit < 260:
                continue
            hit = pygame.sprite.collide_mask(self, enemy)
            if not hit and forward_dir is not None:
                delta = Vector2(enemy.rect.center) - Vector2(self.rect.center)
                dist = delta.length()
                if 0 < dist <= reach_dist and delta.normalize().dot(forward_dir) >= 0.45:
                    hit = True
            if hit:
                damage, is_crit = self.stats.attack()
                enemy.take_damage(damage, pierce=pierce)
                enemy.take_knockback(self)
                self.combat_parts.particle(Vector2(enemy.rect.center), damage, is_crit)

    def take_damage(self, damage):
        """Apply incoming damage if outside the post-hit invulnerability window."""
        test_mode = getattr(self.game, "test_mode", None)
        if test_mode is not None and test_mode.god_mode:
            return
        if now() - self.last_hit >= self.hit_cooldown:
            self.stats._health -= damage
            self.last_hit = now()
            self.light_scale.scale_to_length(self.darkened_size)
            self.game.mixer.play_fx("pHit")
            self.animations.fx(HurtFx())

    def set_angle(self):
        """Aim the player sprite toward the mouse or virtual joystick cursor."""
        if game_input.joystick_enabled and hasattr(self, "cursor"):
            target_pos = Vector2(self.cursor.pos)
        else:
            target_pos = Vector2(self.game.get_mouse_pos())

        player_screen_pos = self.game.cam.apply(self)
        delta_x = target_pos.x - player_screen_pos.centerx
        delta_y = target_pos.y - player_screen_pos.centery
        try:
            self.angle = math.degrees(math.atan2(-delta_y, delta_x)) - 90
        except ValueError:
            self.angle = -90

    def rot_center(self, angle=None):
        """Rotate the current sprite image around its center and refresh hit mask."""
        self.image = self.rot_image(self.image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)
        if self.animations.mode.startswith("hit"):
            self.mask = self.animations.get_mask(self.mask_state)

    def rot_image(self, img, angle=None):
        """Return `img` rotated by `angle` (defaults to self.angle)."""
        rotation = self.angle if angle is None else angle
        return pygame.transform.rotate(img, rotation)

    def spin(self):
        """Increment player angle by spin_speed."""
        self.angle += self.spin_speed

    def change_health(self, value):
        """Heal or damage the player and spawn a floating number particle."""
        self.stats.change_health(value)
        self.health_parts.particle(Vector2(self.rect.center), value, False)

    def collide_check(self):
        """Return the rect of the first colliding Wall or Chest, else False."""
        for obj in self.game.groups.colliders:
            if isinstance(obj, (Wall, Chest)) and self.move_rect.colliderect(obj.rect):
                return obj.rect
        return False

    def get_sprites(self):
        """Return persistent player-owned sprites preserved across room switches."""
        return [self, self.light, self.shield]

    def kill(self, *args):
        """Only remove the player sprite when explicitly forced with arguments."""
        if args:
            super().kill()
