"""Vector math helpers."""

import math


def angle_between(vec_1, vec_2):
    """Return the cosine of the angle between two vectors."""
    return vec_1.dot(vec_2) / (vec_1.length() * vec_2.length())


def distance(point_a, point_b):
    """Return Euclidean distance between two 2D points or sequences."""
    return math.sqrt((point_a[0] - point_b[0]) ** 2 + (point_a[1] - point_b[1]) ** 2)


def distance_squared(point_a, point_b):
    """Return squared Euclidean distance between two 2D points or sequences."""
    return (point_a[0] - point_b[0]) ** 2 + (point_a[1] - point_b[1]) ** 2
