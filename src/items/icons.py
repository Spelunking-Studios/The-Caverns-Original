"""Procedural pixel-art item icons used when custom PNGs are not yet drawn."""

import pygame

RARITY_TINTS = {
    "common": (195, 198, 206),
    "rare": (92, 168, 255),
    "mystic": (198, 118, 255),
    "legendary": (255, 196, 68),
}

MATERIAL_PALETTES = {
    "wooden": ((138, 92, 52), (182, 128, 76), (82, 52, 28)),
    "iron": ((124, 134, 146), (186, 196, 208), (68, 76, 86)),
    "magic": ((92, 146, 232), (170, 224, 255), (46, 68, 148)),
}


def make_rarity_icon(base_path, rarity="common", size=32):
    """Load an existing icon PNG and add a subtle rarity frame tint."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    tint = RARITY_TINTS.get(rarity, RARITY_TINTS["common"])
    pygame.draw.rect(surface, (*tint, 44), (1, 1, size - 2, size - 2), 0, 5)
    pygame.draw.rect(surface, (*tint, 210), (1, 1, size - 2, size - 2), 2, 5)

    try:
        loaded = pygame.image.load(base_path)
        if pygame.display.get_surface() is not None:
            loaded = loaded.convert_alpha()
        inner = pygame.transform.scale(loaded, (size - 8, size - 8))
        surface.blit(inner, (4, 4))
    except (pygame.error, FileNotFoundError):
        pygame.draw.circle(surface, tint, (size // 2, size // 2), size // 4)
    return surface


def make_boots_icon(rarity="common", size=32):
    """Draw a crisp pixel-style boot icon tinted by rarity."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    tint = RARITY_TINTS.get(rarity, RARITY_TINTS["common"])
    pygame.draw.rect(surface, (*tint, 40), (1, 1, size - 2, size - 2), 0, 5)
    pygame.draw.rect(surface, (*tint, 210), (1, 1, size - 2, size - 2), 2, 5)
    dark = tuple(max(0, c - 70) for c in tint)
    boot_pts = [(10, 7), (18, 7), (18, 18), (24, 20), (24, 24), (9, 24)]
    pygame.draw.polygon(surface, tint, boot_pts)
    pygame.draw.polygon(surface, dark, boot_pts, 2)
    pygame.draw.line(surface, (255, 250, 235), (12, 11), (16, 11), 2)
    return surface


def make_weapon_icon(kind, size=32):
    """Draw a clean placeholder pixel-style icon for Glaive, Bow, or Crossbow."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    wood = (146, 98, 56)
    steel = (206, 216, 228)
    edge = (72, 80, 92)
    string = (232, 226, 205)

    if kind == "glaive":
        pygame.draw.line(surface, wood, (7, 26), (22, 11), 3)
        blade = [(19, 10), (27, 4), (25, 13), (21, 15)]
        pygame.draw.polygon(surface, steel, blade)
        pygame.draw.polygon(surface, edge, blade, 1)
    elif kind == "bow":
        arc_rect = pygame.Rect(7, 4, 18, 24)
        pygame.draw.arc(surface, wood, arc_rect, -1.25, 1.25, 3)
        pygame.draw.line(surface, string, (16, 5), (16, 27), 1)
        pygame.draw.line(surface, wood, (8, 16), (25, 16), 2)
        pygame.draw.polygon(surface, steel, [(24, 14), (28, 16), (24, 18)])
    elif kind == "crossbow":
        pygame.draw.line(surface, wood, (6, 25), (23, 8), 3)
        pygame.draw.line(surface, steel, (9, 9), (23, 23), 3)
        pygame.draw.line(surface, string, (10, 10), (14, 17), 1)
        pygame.draw.line(surface, string, (22, 22), (14, 17), 1)
        pygame.draw.polygon(surface, steel, [(22, 6), (27, 5), (26, 10)])
    else:
        pygame.draw.circle(surface, steel, (size // 2, size // 2), 8)
    return surface


def make_shield_icon(shape_name, material, size=32):
    """Draw a distinct silhouette for each shield type and material tier."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    fill, highlight, border = MATERIAL_PALETTES.get(material, MATERIAL_PALETTES["wooden"])
    cx, cy = size // 2, size // 2

    if shape_name == "buckler":
        pygame.draw.circle(surface, fill, (cx, cy), 8)
        pygame.draw.circle(surface, border, (cx, cy), 8, 2)
        pygame.draw.circle(surface, highlight, (cx, cy), 3)
    elif shape_name == "targe":
        pygame.draw.circle(surface, fill, (cx, cy), 11)
        pygame.draw.circle(surface, border, (cx, cy), 11, 2)
        pygame.draw.circle(surface, highlight, (cx, cy), 4)
    elif shape_name == "heater":
        pts = [
            (cx - 10, cy - 11),
            (cx + 10, cy - 11),
            (cx + 8, cy + 2),
            (cx, cy + 12),
            (cx - 8, cy + 2),
        ]
        pygame.draw.polygon(surface, fill, pts)
        pygame.draw.polygon(surface, border, pts, 2)
        pygame.draw.line(surface, highlight, (cx, cy - 9), (cx, cy + 9), 2)
    elif shape_name == "kite":
        pts = [(cx - 9, cy - 12), (cx + 9, cy - 12), (cx + 7, cy), (cx, cy + 14), (cx - 7, cy)]
        pygame.draw.polygon(surface, fill, pts)
        pygame.draw.polygon(surface, border, pts, 2)
        pygame.draw.line(surface, highlight, (cx, cy - 10), (cx, cy + 10), 2)
    else:  # scutum
        rect = pygame.Rect(cx - 10, cy - 13, 20, 26)
        pygame.draw.rect(surface, fill, rect, 0, 5)
        pygame.draw.rect(surface, border, rect, 2, 5)
        pygame.draw.line(surface, highlight, (cx, cy - 11), (cx, cy + 11), 2)
        pygame.draw.circle(surface, highlight, (cx, cy), 3)

    if material == "magic":
        pygame.draw.circle(surface, (220, 246, 255), (cx, cy), 2)
    return surface
