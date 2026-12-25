"""FABRIK inverse-kinematics solver for multi-segment limbs."""


def fabrik(positions, target, distances=None):
    """Move a chain of 2D Vector2 positions in place toward `target`.

    Passing precomputed segment `distances` avoids per-frame square roots.
    """
    tolerance = 1.5
    last = len(positions) - 1

    if distances is None:
        distances = [
            positions[i + 1].distance_to(positions[i])
            for i in range(last)
        ]

    # Fast path for the common 3-joint (2-segment) spider/beetle leg.
    if last == 2:
        p0, p1, p2 = positions[0], positions[1], positions[2]
        d0, d1 = distances[0], distances[1]
        dx = target.x - p0.x
        dy = target.y - p0.y
        total_reach = d0 + d1
        dist_sq = dx * dx + dy * dy

        if dist_sq > total_reach * total_reach:
            dist = dist_sq ** 0.5
            if dist > 0.0:
                inv = 1.0 / dist
                ux, uy = dx * inv, dy * inv
                p1.x = p0.x + ux * d0
                p1.y = p0.y + uy * d0
                p2.x = p1.x + ux * d1
                p2.y = p1.y + uy * d1
            return

        if (p2.x - target.x) ** 2 + (p2.y - target.y) ** 2 <= tolerance * tolerance:
            return

        origin_x, origin_y = p0.x, p0.y
        p2.x, p2.y = target.x, target.y

        # Backward pass: p2 -> p1 -> p0
        bx = p1.x - p2.x
        by = p1.y - p2.y
        b_len = (bx * bx + by * by) ** 0.5
        scale = d1 / b_len if b_len > 0.001 else 0.0
        p1.x = p2.x + bx * scale
        p1.y = p2.y + by * scale

        bx = p0.x - p1.x
        by = p0.y - p1.y
        b_len = (bx * bx + by * by) ** 0.5
        scale = d0 / b_len if b_len > 0.001 else 0.0
        p0.x = p1.x + bx * scale
        p0.y = p1.y + by * scale

        # Forward pass: pin p0 -> p1 -> p2
        p0.x, p0.y = origin_x, origin_y
        fx = p1.x - p0.x
        fy = p1.y - p0.y
        f_len = (fx * fx + fy * fy) ** 0.5
        scale = d0 / f_len if f_len > 0.001 else 0.0
        p1.x = p0.x + fx * scale
        p1.y = p0.y + fy * scale

        fx = p2.x - p1.x
        fy = p2.y - p1.y
        f_len = (fx * fx + fy * fy) ** 0.5
        scale = d1 / f_len if f_len > 0.001 else 0.0
        p2.x = p1.x + fx * scale
        p2.y = p1.y + fy * scale
        return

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
