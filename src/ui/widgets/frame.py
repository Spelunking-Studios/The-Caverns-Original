"""9-slice GUI frame builder."""

import pygame

from src.core.config import asset


def create_frame(width, height, tile_size=32, border_path=None):
    """Build a GUI frame surface from a 3x3 tile sheet.

    `width` and `height` are specified in tiles.
    """
    palette_path = border_path or asset("objects/dialog-frame.png")
    pixel_w = int(width * tile_size)
    pixel_h = int(height * tile_size)
    base_image = pygame.Surface((pixel_w, pixel_h), pygame.SRCALPHA)
    border_palette = pygame.image.load(palette_path).convert_alpha()
    t_width = int(pixel_w / tile_size)
    t_height = int(pixel_h / tile_size)

    # Interior fill tiles
    for x in range(t_width - 1):
        for y in range(t_height - 1):
            base_image.blit(
                border_palette,
                (x * tile_size, y * tile_size),
                (tile_size, tile_size, tile_size, tile_size),
            )

    # Top and bottom edges
    for x in range(1, t_width - 1):
        base_image.blit(
            border_palette,
            (x * tile_size, 0),
            (tile_size, 0, tile_size, tile_size),
        )
        base_image.blit(
            border_palette,
            (x * tile_size, pixel_h - tile_size),
            (tile_size, tile_size * 2, tile_size, tile_size),
        )

    # Left and right edges
    for y in range(1, t_height - 1):
        base_image.blit(
            border_palette,
            (0, y * tile_size),
            (0, tile_size, tile_size, tile_size),
        )
        base_image.blit(
            border_palette,
            (pixel_w - tile_size, y * tile_size),
            (tile_size * 2, tile_size, tile_size, tile_size),
        )

    # Corners
    base_image.blit(border_palette, (0, 0), (0, 0, tile_size, tile_size))
    base_image.blit(
        border_palette,
        (pixel_w - tile_size, 0),
        (tile_size * 2, 0, tile_size, tile_size),
    )
    base_image.blit(
        border_palette,
        (0, pixel_h - tile_size),
        (0, tile_size * 2, tile_size, tile_size),
    )
    base_image.blit(
        border_palette,
        (pixel_w - tile_size, pixel_h - tile_size),
        (tile_size * 2, tile_size * 2, tile_size, tile_size),
    )

    return base_image.convert_alpha()
