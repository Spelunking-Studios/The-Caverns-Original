"""Physics collision types, collision handler registration, and body chains."""

import pymunk
from pygame import Vector2 as Vec

PLAYER_GROUP = 1


class CollisionType:
    """Numeric collision type identifiers used by pymunk."""

    WALL = 1
    PLAYER = 2
    PLAYER_PROJECTILE = 3
    ENEMY = 4
    ENEMY_PROJECTILE = 5
    SHIELD = 6


class Handler:
    """Registers pymunk collision callbacks for the active physics space."""

    def __init__(self, game):
        self.game = game
        self.space = game.space
        self.create_handlers()
        self.create_filters()

    def create_handlers(self):
        """Bind collision type pairs to their handler functions."""
        self.space.on_collision(CollisionType.WALL, CollisionType.PLAYER_PROJECTILE, _kill_other)
        self.space.on_collision(CollisionType.WALL, CollisionType.ENEMY_PROJECTILE, _kill_other)
        self.space.on_collision(
            CollisionType.ENEMY_PROJECTILE,
            CollisionType.SHIELD,
            _kill_enemy_projectile,
        )
        self.space.on_collision(
            CollisionType.ENEMY,
            CollisionType.PLAYER_PROJECTILE,
            _hit_enemy,
        )
        self.space.on_collision(
            CollisionType.PLAYER,
            CollisionType.ENEMY_PROJECTILE,
            _hit_player,
        )

    def create_filters(self):
        """Hook for configuring pymunk shape filters."""


def _kill_other(arbiter, space, data):
    """Kill the non-wall entity involved in a wall collision."""
    for shape in arbiter.shapes:
        if shape.collision_type != CollisionType.WALL:
            shape.body.owner.kill()
            return False
    return True


def _kill_enemy_projectile(arbiter, space, data):
    """Destroy an enemy projectile when it strikes the player's shield."""
    for shape in arbiter.shapes:
        if shape.collision_type == CollisionType.ENEMY_PROJECTILE:
            shape.body.owner.kill()
            return False
    return True


def _hit_enemy(arbiter, space, data):
    """Apply a player projectile hit to an enemy."""
    projectile = None
    enemy = None
    for shape in arbiter.shapes:
        if shape.collision_type == CollisionType.PLAYER_PROJECTILE:
            projectile = shape.body.owner
        elif shape.collision_type == CollisionType.ENEMY:
            enemy = shape.body.owner

    if projectile and enemy:
        projectile.hit(enemy)
        return True
    return False


def _hit_player(arbiter, space, data):
    """Apply an enemy projectile hit to the player."""
    projectile = None
    player = None
    for shape in arbiter.shapes:
        if shape.collision_type == CollisionType.ENEMY_PROJECTILE:
            projectile = shape.body.owner
        elif shape.collision_type == CollisionType.PLAYER:
            player = shape.body.owner

    if projectile and player:
        projectile.hit(player)
        return True
    return False


class Ball:
    """Circular physics body linked to an owning entity."""

    def __init__(self, owner, radius=10, pos=(20, 20), mass=100, moment=100):
        self.owner = owner
        self.body = pymunk.Body(mass, moment)
        self.body.position = pos
        self.body.owner = owner
        self.shape = pymunk.Circle(self.body, radius, (0, 0))
        self.shape.friction = 0.5
        self.shape.collision_type = CollisionType.ENEMY

    def objects(self):
        """Return the (body, shape) tuple for registration in a pymunk space."""
        return self.body, self.shape


class Chain:
    """Pin-jointed chain of Ball bodies used for segmented creatures."""

    def __init__(
        self,
        game,
        owner,
        length,
        pos,
        ball_radius,
        link_distance,
        controller=None,
        **kwargs,
    ):
        self.game = game
        self.owner = owner
        self.length = length
        self.pos = pos
        self.ball_radius = ball_radius
        self.link_distance = link_distance
        self.chain_angles = [0 for _ in range(self.length)]
        self.controller = controller
        self.ball_weight = 300
        self.collision_type = CollisionType.ENEMY
        self.balls = []
        self.joints = []
        self.points = []

        for key, value in kwargs.items():
            setattr(self, key, value)

        self.create()

    def create(self):
        """Instantiate chain segments and connect them with pin joints."""
        x, y = self.pos
        self.balls = []
        for i in range(self.length):
            position = (x + i * self.link_distance, y + i * self.link_distance)
            ball = Ball(self.owner, self.ball_radius, position, self.ball_weight)
            if self.controller and i == 0:
                ball.body.velocity_func = self.controller
            self.balls.append(ball)
            self.game.space.add(*ball.objects())

        self.joints = []
        for i in range(self.length - 1):
            joint = pymunk.PinJoint(
                self.balls[i].body,
                self.balls[i + 1].body,
                (0, 0),
                (0, 0),
            )
            self.joints.append(joint)
            self.game.space.add(joint)
        self.points = [ball.body.position for ball in self.balls]

    def get_points(self):
        """Return the cached world position of each segment body (refresh via update())."""
        if not self.points:
            self.points = [ball.body.position for ball in self.balls]
        return self.points

    def update(self):
        """Cache segment positions and recompute polar angles between consecutive segments."""
        points = [ball.body.position for ball in self.balls]
        self.points = points
        for i in range(1, len(points)):
            delta = points[i] - points[i - 1]
            self.chain_angles[i] = Vec(delta).as_polar()[1]

    def kill(self):
        """Remove all segment bodies, shapes, and joints from the physics space."""
        for ball in self.balls:
            self.game.space.remove(*ball.objects())
        for joint in self.joints:
            self.game.space.remove(joint)
