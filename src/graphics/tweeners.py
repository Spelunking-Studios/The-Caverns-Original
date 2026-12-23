"""Easing functions, single-property tweens, and TweenManager."""

import math
from typing import Any, Callable, Optional, Union

import pygame

from src.core.config import now

TweenValue = Union[float, pygame.Vector2, tuple, list]


class Easing:
    """Collection of easing functions for tweening animations."""

    @staticmethod
    def linear(t: float) -> float:
        """Linear interpolation (no easing)."""
        return t

    @staticmethod
    def ease_in_quad(t: float) -> float:
        """Quadratic ease-in."""
        return t * t

    @staticmethod
    def ease_out_quad(t: float) -> float:
        """Quadratic ease-out."""
        return t * (2 - t)

    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """Quadratic ease-in-out."""
        return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t

    @staticmethod
    def ease_in_cubic(t: float) -> float:
        """Cubic ease-in."""
        return t * t * t

    @staticmethod
    def ease_out_cubic(t: float) -> float:
        """Cubic ease-out."""
        return (t - 1) * (t - 1) * (t - 1) + 1

    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """Cubic ease-in-out."""
        if t < 0.5:
            return 4 * t * t * t
        return (t - 1) * (2 * t - 2) * (2 * t - 2) + 1

    @staticmethod
    def ease_in_sine(t: float) -> float:
        """Sine ease-in."""
        return 1 - math.cos(t * math.pi / 2)

    @staticmethod
    def ease_out_sine(t: float) -> float:
        """Sine ease-out."""
        return math.sin(t * math.pi / 2)

    @staticmethod
    def ease_in_out_sine(t: float) -> float:
        """Sine ease-in-out."""
        return -(math.cos(math.pi * t) - 1) / 2

    @staticmethod
    def ease_in_expo(t: float) -> float:
        """Exponential ease-in."""
        return 0 if t == 0 else math.pow(2, 10 * (t - 1))

    @staticmethod
    def ease_out_expo(t: float) -> float:
        """Exponential ease-out."""
        return 1 if t == 1 else 1 - math.pow(2, -10 * t)

    @staticmethod
    def ease_in_out_expo(t: float) -> float:
        """Exponential ease-in-out."""
        if t == 0:
            return 0
        if t == 1:
            return 1
        if t < 0.5:
            return math.pow(2, 20 * t - 10) / 2
        return (2 - math.pow(2, -20 * t + 10)) / 2

    @staticmethod
    def ease_in_back(t: float) -> float:
        """Back ease-in (overshoots start)."""
        c1 = 1.70158
        c3 = c1 + 1
        return c3 * t * t * t - c1 * t * t

    @staticmethod
    def ease_out_back(t: float) -> float:
        """Back ease-out (overshoots end)."""
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * math.pow(t - 1, 3) + c1 * math.pow(t - 1, 2)

    @staticmethod
    def ease_in_out_back(t: float) -> float:
        """Back ease-in-out."""
        c1 = 1.70158
        c2 = c1 * 1.525
        if t < 0.5:
            return (t * t * ((c2 + 1) * 2 * t - c2)) / 2
        return ((t * 2 - 2) * (t * 2 - 2) * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2

    @staticmethod
    def ease_in_elastic(t: float) -> float:
        """Elastic ease-in."""
        if t == 0:
            return 0
        if t == 1:
            return 1
        return -math.pow(2, 10 * (t - 1)) * math.sin((t - 1.1) * 5 * math.pi)

    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Elastic ease-out."""
        if t == 0:
            return 0
        if t == 1:
            return 1
        return math.pow(2, -10 * t) * math.sin((t - 0.1) * 5 * math.pi) + 1

    @staticmethod
    def ease_in_out_elastic(t: float) -> float:
        """Elastic ease-in-out."""
        if t == 0:
            return 0
        if t == 1:
            return 1
        phase = (2 * math.pi) / 4.5
        if t < 0.5:
            return -(math.pow(2, 20 * t - 10) * math.sin((20 * t - 11.125) * phase)) / 2
        return (math.pow(2, -20 * t + 10) * math.sin((20 * t - 11.125) * phase)) / 2 + 1

    @staticmethod
    def ease_in_bounce(t: float) -> float:
        """Bounce ease-in."""
        return 1 - Easing.ease_out_bounce(1 - t)

    @staticmethod
    def ease_out_bounce(t: float) -> float:
        """Bounce ease-out."""
        n1 = 7.5625
        d1 = 2.75
        if t < 1 / d1:
            return n1 * t * t
        if t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        if t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        t -= 2.625 / d1
        return n1 * t * t + 0.984375

    @staticmethod
    def ease_in_out_bounce(t: float) -> float:
        """Bounce ease-in-out."""
        if t < 0.5:
            return (1 - Easing.ease_out_bounce(1 - 2 * t)) / 2
        return (1 + Easing.ease_out_bounce(2 * t - 1)) / 2


class Tween:
    """Represents a single tween animation."""

    def __init__(
        self,
        start_value: TweenValue,
        end_value: TweenValue,
        duration: float,
        easing: Callable[[float], float] = Easing.linear,
        on_update: Optional[Callable[[Any], None]] = None,
        on_complete: Optional[Callable[[], None]] = None,
        delay: float = 0.0,
        target: Optional[Any] = None,
        attribute: Optional[str] = None,
        loops: int = 0,
        ping_pong: bool = False,
    ):
        self.start_value = start_value
        self.end_value = end_value
        self.duration = duration
        self.easing = easing
        self.on_update = on_update
        self.on_complete = on_complete
        self.delay = delay
        self.target = target
        self.attribute = attribute
        self.loops = loops
        self.ping_pong = ping_pong

        self.start_time = None
        self.elapsed = 0.0
        self.progress = 0.0
        self.is_paused = False
        self.is_complete = False
        self.current_loop = 0
        self.is_reverse = False

        self.is_vector = isinstance(start_value, pygame.Vector2)
        self.is_tuple = isinstance(start_value, (tuple, list))
        self.is_numeric = isinstance(start_value, (int, float))

        if self.is_vector and not isinstance(end_value, pygame.Vector2):
            raise ValueError("start_value and end_value must be the same type")
        if self.is_tuple and not isinstance(end_value, (tuple, list)):
            raise ValueError("start_value and end_value must be the same type")
        if self.is_numeric and not isinstance(end_value, (int, float)):
            raise ValueError("start_value and end_value must be the same type")

    def start(self):
        """Start or restart the tween from the beginning."""
        self.start_time = now()
        self.elapsed = 0.0
        self.progress = 0.0
        self.is_complete = False
        self.current_loop = 0
        self.is_reverse = False

    def pause(self):
        """Pause tween progression."""
        self.is_paused = True

    def resume(self):
        """Resume tween progression, adjusting start_time for paused time."""
        if self.is_paused:
            self.is_paused = False
            if self.start_time is not None:
                self.start_time = now() - self.elapsed

    def stop(self):
        """Stop and mark the tween complete."""
        self.is_complete = True

    def update(self, dt: Optional[float] = None):
        """Advance the tween using `dt` (ms) or wall-clock pygame ticks."""
        if self.is_complete or self.is_paused:
            return

        if self.start_time is None:
            self.start()

        current_time = now()
        if current_time < self.start_time + self.delay:
            return

        if dt is not None:
            self.elapsed += dt
        else:
            self.elapsed = current_time - (self.start_time + self.delay)

        if self.duration > 0:
            self.progress = min(1.0, self.elapsed / self.duration)
        else:
            self.progress = 1.0

        if self.ping_pong and self.current_loop % 2 == 1:
            self.progress = 1.0 - self.progress

        eased_progress = self.easing(self.progress)
        current_value = self._interpolate(self.start_value, self.end_value, eased_progress)

        if self.target is not None and self.attribute is not None:
            self._set_attribute(self.target, self.attribute, current_value)

        if self.on_update:
            self.on_update(current_value)

        if self.progress >= 1.0:
            if self.loops == -1 or self.current_loop < self.loops:
                self.current_loop += 1
                self.elapsed = 0.0
                self.progress = 0.0
                self.start_time = now()
                if self.ping_pong:
                    self.start_value, self.end_value = self.end_value, self.start_value
            else:
                self.is_complete = True
                if self.on_complete:
                    self.on_complete()

    def _interpolate(self, start: Any, end: Any, t: float) -> Any:
        """Interpolate between start and end values at progress `t`."""
        if self.is_numeric:
            return start + (end - start) * t
        if self.is_vector:
            return pygame.Vector2(
                start.x + (end.x - start.x) * t,
                start.y + (end.y - start.y) * t,
            )
        if self.is_tuple:
            if len(start) != len(end):
                raise ValueError("start_value and end_value tuples must have the same length")
            return tuple(start[i] + (end[i] - start[i]) * t for i in range(len(start)))
        return start + (end - start) * t

    def _set_attribute(self, target: Any, attribute: str, value: Any):
        """Set a direct or dotted attribute path on `target`."""
        if "." in attribute:
            parts = attribute.split(".")
            obj = target
            for part in parts[:-1]:
                obj = getattr(obj, part)
            setattr(obj, parts[-1], value)
        else:
            setattr(target, attribute, value)

    def get_value(self) -> Any:
        """Return the current interpolated value."""
        if self.start_time is None:
            return self.start_value
        return self._interpolate(self.start_value, self.end_value, self.easing(self.progress))


class TweenManager:
    """Manages updates and lifecycle for multiple active Tween instances."""

    def __init__(self):
        self.tweens = []
        self.paused = False

    def create(
        self,
        start_value: TweenValue,
        end_value: TweenValue,
        duration: float,
        easing: Callable[[float], float] = Easing.linear,
        on_update: Optional[Callable[[Any], None]] = None,
        on_complete: Optional[Callable[[], None]] = None,
        delay: float = 0.0,
        target: Optional[Any] = None,
        attribute: Optional[str] = None,
        loops: int = 0,
        ping_pong: bool = False,
    ) -> Tween:
        """Create, register, and return a new Tween."""
        tween = Tween(
            start_value=start_value,
            end_value=end_value,
            duration=duration,
            easing=easing,
            on_update=on_update,
            on_complete=on_complete,
            delay=delay,
            target=target,
            attribute=attribute,
            loops=loops,
            ping_pong=ping_pong,
        )
        self.tweens.append(tween)
        return tween

    def tween(
        self,
        target: Any,
        attribute: str,
        end_value: TweenValue,
        duration: float,
        easing: Callable[[float], float] = Easing.linear,
        on_update: Optional[Callable[[Any], None]] = None,
        on_complete: Optional[Callable[[], None]] = None,
        delay: float = 0.0,
        loops: int = 0,
        ping_pong: bool = False,
    ) -> Tween:
        """Convenience method to tween a direct or dotted attribute on `target`."""
        obj = target
        for part in attribute.split("."):
            obj = getattr(obj, part)
        start_value = obj

        if isinstance(start_value, pygame.Vector2) and not isinstance(end_value, pygame.Vector2):
            if isinstance(end_value, (int, float)):
                end_value = pygame.Vector2(end_value, end_value)
            else:
                end_value = pygame.Vector2(end_value)

        return self.create(
            start_value=start_value,
            end_value=end_value,
            duration=duration,
            easing=easing,
            on_update=on_update,
            on_complete=on_complete,
            delay=delay,
            target=target,
            attribute=attribute,
            loops=loops,
            ping_pong=ping_pong,
        )

    def update(self, dt: Optional[float] = None):
        """Update all active tweens and prune completed ones."""
        if self.paused:
            return

        for tween in self.tweens:
            tween.update(dt)

        self.tweens = [tween for tween in self.tweens if not tween.is_complete]

    def remove(self, tween: Tween):
        """Remove a specific tween if managed."""
        if tween in self.tweens:
            self.tweens.remove(tween)

    def remove_all(self):
        """Remove all managed tweens."""
        self.tweens.clear()

    def pause(self):
        """Pause the manager and all managed tweens."""
        self.paused = True
        for tween in self.tweens:
            tween.pause()

    def resume(self):
        """Resume the manager and all managed tweens."""
        self.paused = False
        for tween in self.tweens:
            tween.resume()

    def pause_tween(self, tween: Tween):
        """Pause a specific tween."""
        tween.pause()

    def resume_tween(self, tween: Tween):
        """Resume a specific tween."""
        tween.resume()

    def stop_tween(self, tween: Tween):
        """Stop and remove a specific tween."""
        tween.stop()
        self.remove(tween)

    def get_active_count(self) -> int:
        """Return the number of active managed tweens."""
        return len(self.tweens)

    def clear(self):
        """Alias for remove_all."""
        self.remove_all()
