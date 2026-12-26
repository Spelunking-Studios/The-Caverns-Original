"""Pure-Python cellular automata cavern generator.

Shared by both the live game (`ProceduralRoom`) and the standalone Cavern Lab
(`uv run python -m src.tools.cavern_lab`).
"""

from collections import deque
from dataclasses import dataclass, field, replace
import math
import random

from src.core import balance

FLOOR = 0
WALL = 1


@dataclass
class CavernConfig:
    """Tuning parameters for generating a single continuous cavern."""

    name: str = "Balanced Cavern"
    width: int = 96
    height: int = 72
    fill_chance: float = 0.49
    smoothing_steps: int = 5
    birth_limit: int = 5
    death_limit: int = 4
    carve_spine: bool = True
    spine_chambers: int = 3
    chamber_radius: int = 4
    tunnel_radius: int = 2
    keep_only_largest_region: bool = False
    min_pocket_size: int = 18
    depth: int = 1
    challenge_rating: int = 12
    enemy_count: int = 18
    chest_count: int = 3
    campfire_count: int = 1
    fungus_count: int = 14
    border_thickness: int = 3


PRESETS = [
    CavernConfig(
        name="1: Balanced Cavern",
        width=96,
        height=72,
        fill_chance=0.49,
        smoothing_steps=5,
        carve_spine=True,
        spine_chambers=3,
        border_thickness=3,
    ),
    CavernConfig(
        name="2: Winding Tunnels",
        width=100,
        height=74,
        fill_chance=0.50,
        smoothing_steps=4,
        birth_limit=5,
        death_limit=4,
        carve_spine=True,
        spine_chambers=4,
        chamber_radius=3,
        tunnel_radius=1,
        enemy_count=22,
    ),
    CavernConfig(
        name="3: Open Boss Arena",
        width=84,
        height=64,
        fill_chance=0.38,
        smoothing_steps=6,
        birth_limit=5,
        death_limit=4,
        carve_spine=True,
        spine_chambers=2,
        chamber_radius=7,
        keep_only_largest_region=True,
        enemy_count=10,
        chest_count=2,
    ),
    CavernConfig(
        name="4: Tight Pillars",
        width=96,
        height=72,
        fill_chance=0.47,
        smoothing_steps=3,
        birth_limit=5,
        death_limit=4,
        carve_spine=True,
        spine_chambers=3,
        chamber_radius=3,
        enemy_count=24,
        fungus_count=20,
    ),
    CavernConfig(
        name="5: Deep Abyss",
        width=112,
        height=82,
        fill_chance=0.46,
        smoothing_steps=5,
        carve_spine=True,
        spine_chambers=4,
        chamber_radius=5,
        depth=5,
        enemy_count=30,
        chest_count=4,
        campfire_count=2,
        fungus_count=24,
    ),
]


def config_for_depth(depth):
    """Return a depth-scaled CavernConfig with growing size and challenge rating."""
    depth = max(1, int(depth))
    if depth % 4 == 0:
        base = PRESETS[2]  # Every 4th depth opens into a wider arena
    elif depth % 3 == 0:
        base = PRESETS[1]  # Winding tunnels
    elif depth % 2 == 0:
        base = PRESETS[3]  # Tight pillars
    else:
        base = PRESETS[0]  # Balanced cavern

    growth = depth - 1
    width, height = balance.cavern_size_for_depth(depth)
    cr_budget = balance.challenge_rating_for_depth(depth)
    return replace(
        base,
        name=f"Depth {depth} ({base.name.split(': ', 1)[-1]})",
        width=width,
        height=height,
        depth=depth,
        challenge_rating=cr_budget,
        # Allow enough candidate spawn slots to fill the CR budget even with CR-1 enemies.
        enemy_count=min(60, cr_budget),
        chest_count=min(6, max(1, 2 + growth // 2)),
        campfire_count=min(3, max(1, 1 + growth // 3)),
        # Fewer glowing mushrooms grow deeper underground for mounting darkness.
        fungus_count=max(2, 14 - growth * 2),
    )


@dataclass
class SpawnMarker:
    """Represents a world object or enemy placement inside a generated cavern."""

    kind: str
    tile: tuple[int, int]
    label: str = ""
    tier: int = 0


@dataclass
class CavernData:
    """Complete generated cavern grid, metrics, colliders, and spawn placements."""

    seed: int
    config: CavernConfig
    grid: list[list[int]]
    distances: dict[tuple[int, int], int]
    max_distance: int
    entrance: tuple[int, int]
    key_tile: tuple[int, int]
    markers: list[SpawnMarker] = field(default_factory=list)
    merged_rects: list[tuple[int, int, int, int]] = field(default_factory=list)
    boundary_segments: list[tuple[tuple[float, float], tuple[float, float]]] = field(
        default_factory=list
    )
    floor_count: int = 0
    wall_count: int = 0
    raw_wall_tiles: int = 0
    region_count_before_connect: int = 0
    tunnels_carved: int = 0


def _in_bounds(x, y, width, height, margin=0):
    return margin <= x < width - margin and margin <= y < height - margin


def _carve_circle(grid, cx, cy, radius, border=2):
    height = len(grid)
    width = len(grid[0])
    r_sq = radius * radius
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            if _in_bounds(x, y, width, height, margin=border):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r_sq:
                    grid[y][x] = FLOOR


def _carve_drunken_tunnel(grid, start, end, radius, rng, border=2):
    """Carve an organic winding corridor guaranteed to connect `start` and `end`."""
    x, y = start
    tx, ty = end
    steps = 0
    max_steps = (abs(tx - x) + abs(ty - y)) * 4 + 40
    while (x, y) != (tx, ty) and steps < max_steps:
        _carve_circle(grid, x, y, radius, border=border)
        if rng.random() < 0.72:
            dx = 0 if x == tx else (1 if tx > x else -1)
            dy = 0 if y == ty else (1 if ty > y else -1)
            if dx != 0 and dy != 0:
                if rng.random() < 0.5:
                    x += dx
                else:
                    y += dy
            else:
                x += dx
                y += dy
        else:
            ox, oy = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            if _in_bounds(x + ox, y + oy, len(grid[0]), len(grid), margin=border):
                x += ox
                y += oy
        steps += 1

    # Guarantee connection even if the drunken walk exhausted `max_steps`.
    while (x, y) != (tx, ty):
        _carve_circle(grid, x, y, radius, border=border)
        if x != tx:
            x += 1 if tx > x else -1
        elif y != ty:
            y += 1 if ty > y else -1
    _carve_circle(grid, tx, ty, radius, border=border)


def _init_grid(cfg, rng):
    """Create initial random wall/floor grid with solid borders and optional spine."""
    grid = [
        [WALL if rng.random() < cfg.fill_chance else FLOOR for _ in range(cfg.width)]
        for _ in range(cfg.height)
    ]

    for y in range(cfg.height):
        for x in range(cfg.width):
            if not _in_bounds(x, y, cfg.width, cfg.height, margin=cfg.border_thickness):
                grid[y][x] = WALL

    if cfg.carve_spine and cfg.spine_chambers >= 2:
        margin_x = max(cfg.border_thickness + cfg.chamber_radius + 2, cfg.width // 8)
        margin_y = max(cfg.border_thickness + cfg.chamber_radius + 2, cfg.height // 8)
        chambers = []
        for _ in range(cfg.spine_chambers):
            cx = rng.randint(margin_x, cfg.width - margin_x - 1)
            cy = rng.randint(margin_y, cfg.height - margin_y - 1)
            chambers.append((cx, cy))
            _carve_circle(grid, cx, cy, cfg.chamber_radius, border=cfg.border_thickness)

        for i in range(len(chambers) - 1):
            _carve_drunken_tunnel(
                grid,
                chambers[i],
                chambers[i + 1],
                cfg.tunnel_radius,
                rng,
                border=cfg.border_thickness,
            )

    return grid


def _count_wall_neighbors(grid, x, y):
    height = len(grid)
    width = len(grid[0])
    total = 0
    for ny in range(y - 1, y + 2):
        for nx in range(x - 1, x + 2):
            if nx == x and ny == y:
                continue
            if not _in_bounds(nx, ny, width, height) or grid[ny][nx] == WALL:
                total += 1
    return total


def _smooth_once(grid, cfg):
    """Apply one cellular automata smoothing iteration."""
    height = cfg.height
    width = cfg.width
    next_grid = [[WALL for _ in range(width)] for _ in range(height)]

    for y in range(cfg.border_thickness, height - cfg.border_thickness):
        for x in range(cfg.border_thickness, width - cfg.border_thickness):
            walls = _count_wall_neighbors(grid, x, y)
            if grid[y][x] == WALL:
                next_grid[y][x] = WALL if walls >= cfg.death_limit else FLOOR
            else:
                next_grid[y][x] = WALL if walls >= cfg.birth_limit else FLOOR

    return next_grid


def _find_floor_regions(grid):
    """Return list of connected floor regions sorted largest-first."""
    height = len(grid)
    width = len(grid[0])
    visited = [[False] * width for _ in range(height)]
    regions = []

    for y in range(height):
        for x in range(width):
            if grid[y][x] != FLOOR or visited[y][x]:
                continue
            region = []
            queue = deque([(x, y)])
            visited[y][x] = True
            while queue:
                cx, cy = queue.popleft()
                region.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if (
                        _in_bounds(nx, ny, width, height)
                        and not visited[ny][nx]
                        and grid[ny][nx] == FLOOR
                    ):
                        visited[ny][nx] = True
                        queue.append((nx, ny))
            regions.append(region)

    regions.sort(key=len, reverse=True)
    return regions


def _ensure_connected(grid, cfg, rng):
    """Ensure the entire walkable cave is one single connected region."""
    regions = _find_floor_regions(grid)
    region_count = len(regions)
    tunnels = 0

    if not regions:
        _carve_circle(grid, cfg.width // 2, cfg.height // 2, 6, border=cfg.border_thickness)
        return 1, 0

    main_region = set(regions[0])
    for region in regions[1:]:
        if cfg.keep_only_largest_region or len(region) < cfg.min_pocket_size:
            for rx, ry in region:
                grid[ry][rx] = WALL
            continue

        sample_pocket = rng.choice(region)
        sample_main = rng.sample(list(main_region), k=min(80, len(main_region)))
        closest = min(
            sample_main,
            key=lambda p: (p[0] - sample_pocket[0]) ** 2 + (p[1] - sample_pocket[1]) ** 2,
        )
        _carve_drunken_tunnel(
            grid,
            sample_pocket,
            closest,
            radius=max(1, cfg.tunnel_radius),
            rng=rng,
            border=cfg.border_thickness,
        )
        main_region.update(region)
        tunnels += 1

    # Final pass: remove any stray diagonal-only or orphaned pockets.
    final_regions = _find_floor_regions(grid)
    for orphan in final_regions[1:]:
        for rx, ry in orphan:
            grid[ry][rx] = WALL

    return region_count, tunnels


def _bfs_distances(grid, origin):
    """Compute shortest floor-tile distances from `origin`."""
    height = len(grid)
    width = len(grid[0])
    distances = {origin: 0}
    queue = deque([origin])

    while queue:
        cx, cy = queue.popleft()
        next_dist = distances[(cx, cy)] + 1
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (
                _in_bounds(nx, ny, width, height)
                and grid[ny][nx] == FLOOR
                and (nx, ny) not in distances
            ):
                distances[(nx, ny)] = next_dist
                queue.append((nx, ny))

    return distances


def _open_clearance(grid, x, y, radius=1):
    """Return True if all tiles within `radius` around (x, y) are FLOOR."""
    height = len(grid)
    width = len(grid[0])
    for ny in range(y - radius, y + radius + 1):
        for nx in range(x - radius, x + radius + 1):
            if not _in_bounds(nx, ny, width, height) or grid[ny][nx] != FLOOR:
                return False
    return True


def _wall_neighbor_count_4(grid, x, y):
    height = len(grid)
    width = len(grid[0])
    count = 0
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if not _in_bounds(nx, ny, width, height) or grid[ny][nx] == WALL:
            count += 1
    return count


def _merge_wall_rects(grid):
    """Greedy-merge adjacent wall tiles into axis-aligned rectangles (x, y, w, h)."""
    height = len(grid)
    width = len(grid[0])
    used = [[False] * width for _ in range(height)]
    rects = []

    for y in range(height):
        for x in range(width):
            if grid[y][x] != WALL or used[y][x]:
                continue

            rect_w = 1
            while x + rect_w < width and grid[y][x + rect_w] == WALL and not used[y][x + rect_w]:
                rect_w += 1

            rect_h = 1
            while y + rect_h < height:
                if all(
                    grid[y + rect_h][x + dx] == WALL and not used[y + rect_h][x + dx]
                    for dx in range(rect_w)
                ):
                    rect_h += 1
                else:
                    break

            for dy in range(rect_h):
                for dx in range(rect_w):
                    used[y + dy][x + dx] = True

            rects.append((x, y, rect_w, rect_h))

    return rects


# Marching squares lookup in doubled integer coords (half-tile precision).
# Corners: TL=8 (0,0), TR=4 (2,0), BR=2 (2,2), BL=1 (0,2)
# Midpoints: T=(1,0), R=(2,1), B=(1,2), L=(0,1)
_MS_T = (1, 0)
_MS_R = (2, 1)
_MS_B = (1, 2)
_MS_L = (0, 1)
_MARCHING_SQUARES_EDGES = {
    0: (),
    1: ((_MS_L, _MS_B),),
    2: ((_MS_B, _MS_R),),
    3: ((_MS_L, _MS_R),),
    4: ((_MS_T, _MS_R),),
    5: ((_MS_L, _MS_T), (_MS_B, _MS_R)),
    6: ((_MS_T, _MS_B),),
    7: ((_MS_L, _MS_T),),
    8: ((_MS_L, _MS_T),),
    9: ((_MS_T, _MS_B),),
    10: ((_MS_L, _MS_B), (_MS_T, _MS_R)),
    11: ((_MS_T, _MS_R),),
    12: ((_MS_L, _MS_R),),
    13: ((_MS_B, _MS_R),),
    14: ((_MS_L, _MS_B),),
    15: (),
}


def _merge_collinear_segments(raw_segments):
    """Merge adjacent collinear segments given in exact integer coordinates."""
    grouped = {}
    for p1, p2 in raw_segments:
        if p1 > p2:
            p1, p2 = p2, p1
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        if dx == 0 and dy == 0:
            continue
        divisor = math.gcd(abs(dx), abs(dy))
        direction = (dx // divisor, dy // divisor)
        # Canonical line offset (signed perpendicular distance) groups collinear edges.
        normal_key = (direction[0], direction[1], direction[0] * p1[1] - direction[1] * p1[0])
        grouped.setdefault(normal_key, []).append((p1, p2))

    merged = []
    for (dir_x, dir_y, _offset), segs in grouped.items():
        # Sort along the line's direction vector and merge touching/overlapping runs.
        segs.sort(key=lambda seg: (seg[0][0] * dir_x + seg[0][1] * dir_y))
        cur_start, cur_end = segs[0]
        cur_end_proj = cur_end[0] * dir_x + cur_end[1] * dir_y
        for start, end in segs[1:]:
            start_proj = start[0] * dir_x + start[1] * dir_y
            end_proj = end[0] * dir_x + end[1] * dir_y
            if start_proj <= cur_end_proj:
                if end_proj > cur_end_proj:
                    cur_end = end
                    cur_end_proj = end_proj
            else:
                merged.append((cur_start, cur_end))
                cur_start, cur_end = start, end
                cur_end_proj = end_proj
        merged.append((cur_start, cur_end))

    return merged


def _extract_boundary_segments(grid):
    """Extract merged horizontal, vertical, and 45-degree diagonal wall contours."""
    height = len(grid)
    width = len(grid[0])
    raw_doubled = []

    for y in range(height - 1):
        row = grid[y]
        next_row = grid[y + 1]
        # Offset by +1 in doubled coords to align cell corners with tile centers (+0.5).
        base_y = y * 2 + 1
        for x in range(width - 1):
            mask = (
                (8 if row[x] == WALL else 0)
                | (4 if row[x + 1] == WALL else 0)
                | (2 if next_row[x + 1] == WALL else 0)
                | (1 if next_row[x] == WALL else 0)
            )
            edges = _MARCHING_SQUARES_EDGES[mask]
            if not edges:
                continue
            base_x = x * 2 + 1
            for (ax, ay), (bx, by) in edges:
                raw_doubled.append(((base_x + ax, base_y + ay), (base_x + bx, base_y + by)))

    merged_doubled = _merge_collinear_segments(raw_doubled)
    return [((x1 * 0.5, y1 * 0.5), (x2 * 0.5, y2 * 0.5)) for (x1, y1), (x2, y2) in merged_doubled]


def _place_markers(grid, distances, entrance, cfg, rng):
    """Place Exit, Seal Key, chests, campfires, glowing fungus, and tiered enemies."""
    markers = [SpawnMarker("entrance", entrance, "Entrance / Exit")]
    max_dist = max(distances.values()) if distances else 1

    def dist_to(tile, others):
        return min(
            (math.hypot(tile[0] - o[0], tile[1] - o[1]) for o in others),
            default=999.0,
        )

    far_threshold = int(max_dist * 0.85)
    far_candidates = [
        tile for tile, dist in distances.items()
        if dist >= far_threshold and _open_clearance(grid, tile[0], tile[1], radius=1)
    ]
    if not far_candidates:
        far_candidates = [max(distances, key=distances.get)]
    key_tile = rng.choice(far_candidates)
    markers.append(SpawnMarker("key", key_tile, "Seal Key"))

    occupied = [entrance, key_tile]

    alcove_candidates = [
        tile for tile, dist in distances.items()
        if dist >= max(8, int(max_dist * 0.25))
        and _wall_neighbor_count_4(grid, tile[0], tile[1]) >= 2
        and dist_to(tile, occupied) >= 6
    ]
    rng.shuffle(alcove_candidates)

    for _ in range(cfg.chest_count):
        if not alcove_candidates:
            break
        tile = alcove_candidates.pop()
        if dist_to(tile, occupied) >= 8:
            markers.append(SpawnMarker("chest", tile, "Chest"))
            occupied.append(tile)

    for _ in range(cfg.campfire_count):
        if not alcove_candidates:
            break
        tile = alcove_candidates.pop()
        if dist_to(tile, occupied) >= 8:
            markers.append(SpawnMarker("campfire", tile, "Campfire"))
            occupied.append(tile)

    wall_huggers = [
        tile for tile in distances
        if _wall_neighbor_count_4(grid, tile[0], tile[1]) >= 1
        and dist_to(tile, occupied) >= 3
    ]
    rng.shuffle(wall_huggers)
    for tile in wall_huggers[:cfg.fungus_count]:
        markers.append(SpawnMarker("fungus", tile, "Fungus"))

    enemy_pool = [
        tile for tile, dist in distances.items()
        if dist >= 8 and _open_clearance(grid, tile[0], tile[1], radius=1)
    ]
    rng.shuffle(enemy_pool)
    placed_enemies = []
    for tile in enemy_pool:
        if len(placed_enemies) >= cfg.enemy_count:
            break
        if dist_to(tile, placed_enemies) < 4 or dist_to(tile, [entrance]) < 8:
            continue
        ratio = distances[tile] / max(1, max_dist)
        if ratio < 0.38:
            tier, label = 1, "Beetle / Bat"
        elif ratio < 0.72:
            tier, label = 2, "Fire / Silver / Boom"
        else:
            tier, label = 3, "Rock / Elite"
        markers.append(SpawnMarker("enemy", tile, label, tier=tier))
        placed_enemies.append(tile)

    return key_tile, markers


def generate_cavern(config=None, seed=None):
    """Generate a complete connected cellular automata cavern and collider preview."""
    cfg = config or PRESETS[0]
    actual_seed = seed if seed is not None else random.randint(0, 999_999)
    rng = random.Random(actual_seed)

    grid = _init_grid(cfg, rng)
    for _ in range(cfg.smoothing_steps):
        grid = _smooth_once(grid, cfg)

    region_count, tunnels = _ensure_connected(grid, cfg, rng)

    open_tiles = [
        (x, y)
        for y in range(cfg.height)
        for x in range(cfg.width)
        if grid[y][x] == FLOOR and _open_clearance(grid, x, y, radius=1)
    ]
    if not open_tiles:
        open_tiles = [
            (x, y)
            for y in range(cfg.height)
            for x in range(cfg.width)
            if grid[y][x] == FLOOR
        ]

    bottom_half = [tile for tile in open_tiles if tile[1] >= cfg.height // 2]
    entrance = rng.choice(bottom_half if bottom_half else open_tiles)

    distances = _bfs_distances(grid, entrance)
    max_distance = max(distances.values()) if distances else 0
    key_tile, markers = _place_markers(grid, distances, entrance, cfg, rng)

    merged_rects = _merge_wall_rects(grid)
    boundary_segments = _extract_boundary_segments(grid)

    floor_count = len(distances)
    raw_wall_tiles = sum(1 for row in grid for cell in row if cell == WALL)

    return CavernData(
        seed=actual_seed,
        config=cfg,
        grid=grid,
        distances=distances,
        max_distance=max_distance,
        entrance=entrance,
        key_tile=key_tile,
        markers=markers,
        merged_rects=merged_rects,
        boundary_segments=boundary_segments,
        floor_count=floor_count,
        wall_count=raw_wall_tiles,
        raw_wall_tiles=raw_wall_tiles,
        region_count_before_connect=region_count,
        tunnels_carved=tunnels,
    )
