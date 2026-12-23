"""Pure helper utilities (math, inverse kinematics, test stubs, debug decorator)."""

import os
import random

from .fabrik import fabrik
from .math import angle_between, distance, distance_squared


class ObjT:
    """Lightweight stand-in for a Tiled map object when spawning dynamically."""

    def __init__(self, **kwargs):
        self.x = 0
        self.y = 0
        self.width = 20
        self.height = 20
        self.id = random.random()

        for key, value in kwargs.items():
            setattr(self, key, value)

        self.properties = self.__dict__


def print_stats(func):
    """Decorator that logs attributes set by `func` to stats.txt."""
    output = "stats.txt"
    if os.path.isfile(output):
        os.remove(output)

    class Temp:
        pass

    def wrapper(arg):
        func(Temp)
        with open(output, "a", encoding="utf-8") as file_handle:
            file_handle.write(f"-----{arg.__class__.__name__}-----\n")
            for key, value in Temp.__dict__.items():
                if not key.startswith("_"):
                    file_handle.write(f"* {key}: {value}\n")
            file_handle.write("\n\n")
        return func(arg)

    return wrapper


__all__ = [
    "ObjT",
    "angle_between",
    "distance",
    "distance_squared",
    "fabrik",
    "print_stats",
]
