"""FABRIK inverse-kinematics solver for multi-segment limbs."""


def fabrik(positions, target):
    """Move a chain of 2D Vector2 positions in place toward `target`."""
    tolerance = 1.5
    last = len(positions) - 1

    distances = [
        positions[i + 1].distance_to(positions[i])
        for i in range(last)
    ]

    if positions[0].distance_to(target) > sum(distances):
        for i in range(last):
            segment_dist = target.distance_to(positions[i])
            if segment_dist == 0:
                continue
            delta = distances[i] / segment_dist
            positions[i + 1] = (1 - delta) * positions[i] + delta * target
        return

    origin = positions[0].copy()
    if positions[last].distance_to(target) > tolerance:
        positions[last] = target
        for i in range(last - 1, -1, -1):
            segment_dist = positions[i + 1].distance_to(positions[i])
            delta = distances[i] / max(segment_dist, 0.001)
            positions[i] = (1 - delta) * positions[i + 1] + delta * positions[i]

        positions[0] = origin
        for i in range(last):
            segment_dist = positions[i + 1].distance_to(positions[i])
            delta = distances[i] / max(segment_dist, 0.001)
            positions[i + 1] = (1 - delta) * positions[i] + delta * positions[i + 1]
