"""Renders generated CavernData into an atmospheric baked pygame Surface."""

import random

import pygame

from .generator import FLOOR, WALL

# Organic cavern palette aligned with src.graphics.colors
WALL_DEEP = (18, 19, 26)
WALL_EDGE = (54, 62, 72)
WALL_FACE = (74, 82, 92)
WALL_LIP = (98, 108, 118)
FLOOR_BASE = (48, 42, 46)
FLOOR_ALT = (56, 48, 52)
FLOOR_DARK = (40, 36, 40)
PEBBLE_COLOR = (72, 64, 68)
CRACK_COLOR = (30, 26, 30)


def _wall_neighbor_exposed(grid, x, y):
    height = len(grid)
    width = len(grid[0])
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] == FLOOR:
            return True
    return False


def bake_cavern_surface(data, tile_size=48):
    """Bake the entire cellular automata cavern grid into a single Surface."""
    cfg = data.config
    grid = data.grid
    width_px = cfg.width * tile_size
    height_px = cfg.height * tile_size
    surface = pygame.Surface((width_px, height_px))
    surface.fill(WALL_DEEP)

    rng = random.Random(data.seed ^ 0xC0FFEE)

    for y in range(cfg.height):
        py = y * tile_size
        for x in range(cfg.width):
            px = x * tile_size
            rect = (px, py, tile_size, tile_size)

            if grid[y][x] == WALL:
                if not _wall_neighbor_exposed(grid, x, y):
                    continue

                pygame.draw.rect(surface, WALL_EDGE, rect)

                # Give south-facing walls a subtle rock cliff face for 2.5D depth.
                if y + 1 < cfg.height and grid[y + 1][x] == FLOOR:
                    face_h = max(4, tile_size // 3)
                    pygame.draw.rect(
                        surface,
                        WALL_FACE,
                        (px, py + tile_size - face_h, tile_size, face_h),
                    )
                    pygame.draw.rect(
                        surface,
                        WALL_LIP,
                        (px, py + tile_size - face_h, tile_size, 2),
                    )
                # Rim highlights on east/west/north edges for crisp readability.
                if x > 0 and grid[y][x - 1] == FLOOR:
                    pygame.draw.rect(surface, WALL_LIP, (px, py, 2, tile_size))
                if x + 1 < cfg.width and grid[y][x + 1] == FLOOR:
                    pygame.draw.rect(surface, WALL_LIP, (px + tile_size - 2, py, 2, tile_size))
                if y > 0 and grid[y - 1][x] == FLOOR:
                    pygame.draw.rect(surface, WALL_LIP, (px, py, tile_size, 2))
            else:
                roll = rng.random()
                if roll < 0.22:
                    color = FLOOR_ALT
                elif roll < 0.36:
                    color = FLOOR_DARK
                else:
                    color = FLOOR_BASE
                pygame.draw.rect(surface, color, rect)

                # Subtle floor pebble/crack details so chambers feel varied & lived-in.
                detail = rng.random()
                if detail < 0.14:
                    cx = px + rng.randint(6, max(7, tile_size - 6))
                    cy = py + rng.randint(6, max(7, tile_size - 6))
                    pygame.draw.circle(surface, PEBBLE_COLOR, (cx, cy), rng.randint(2, 4))
                elif detail < 0.20:
                    x1 = px + rng.randint(4, max(5, tile_size - 10))
                    y1 = py + rng.randint(4, max(5, tile_size - 10))
                    x2 = x1 + rng.randint(-8, 8)
                    y2 = y1 + rng.randint(-6, 6)
                    pygame.draw.line(surface, CRACK_COLOR, (x1, y1), (x2, y2), 1)

    if pygame.display.get_surface() is not None:
        return surface.convert()
    return surface
