"""Permanent interactive Cavern Lab powered by the live production generator.

Because this tool imports directly from `src.world.procedural`, any edits you
make to `src/world/procedural/generator.py` appear here immediately.

Run interactively:
    uv run python -m src.tools.cavern_lab

Export sample PNGs headlessly:
    uv run python -m src.tools.cavern_lab --headless --presets 1 2 3 4 5
"""

import argparse
from dataclasses import replace
import os
import random

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "hide")

import pygame  # noqa: E402

from src.world.procedural.generator import (  # noqa: E402
    FLOOR,
    PRESETS,
    WALL,
    generate_cavern,
)

OUTPUT_DIR = os.path.join(
    os.path.dirname(os.path.realpath(__file__)),
    "..",
    "..",
    "tests",
    "cavern_gen",
    "output",
)
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 820
SIDEBAR_WIDTH = 280
MAP_AREA_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

BG_COLOR = (14, 15, 22)
WALL_DEEP = (20, 21, 29)
WALL_EDGE = (58, 66, 76)
WALL_HIGHLIGHT = (88, 99, 110)
FLOOR_BASE = (50, 44, 48)
FLOOR_ALT = (58, 50, 54)
FLOOR_DARK = (42, 38, 42)
PANEL_BG = (20, 20, 28)
PANEL_BORDER = (118, 92, 62)
TEXT_MAIN = (232, 226, 212)
TEXT_DIM = (156, 162, 168)
ACCENT = (224, 174, 96)

MARKER_COLORS = {
    "entrance": (80, 235, 255),
    "key": (255, 224, 70),
    "chest": (219, 148, 60),
    "campfire": (255, 112, 42),
    "fungus": (102, 225, 185),
    "enemy_1": (235, 108, 108),
    "enemy_2": (235, 72, 130),
    "enemy_3": (200, 62, 235),
}


def _heatmap_color(ratio):
    """Map normalized BFS distance [0, 1] from cool cyan-blue to warm ember red."""
    ratio = max(0.0, min(1.0, ratio))
    if ratio < 0.5:
        t = ratio * 2.0
        return (int(35 + 185 * t), int(145 + 55 * t), int(185 - 115 * t))
    t = (ratio - 0.5) * 2.0
    return (int(220 + 25 * t), int(200 - 145 * t), int(70 - 30 * t))


def _wall_neighbor_exposed(grid, x, y):
    height = len(grid)
    width = len(grid[0])
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] == FLOOR:
            return True
    return False


def render_cavern_surface(
    data,
    show_heatmap=False,
    show_rects=False,
    show_contours=False,
    show_markers=True,
):
    """Render a CavernData object into a full pygame Surface with HUD sidebar."""
    surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    surface.fill(BG_COLOR)

    cfg = data.config
    tile_size = max(
        4,
        min(
            (MAP_AREA_WIDTH - 24) // cfg.width,
            (WINDOW_HEIGHT - 24) // cfg.height,
        ),
    )
    map_w = cfg.width * tile_size
    map_h = cfg.height * tile_size
    offset_x = (MAP_AREA_WIDTH - map_w) // 2
    offset_y = (WINDOW_HEIGHT - map_h) // 2

    rng_noise = random.Random(data.seed ^ 0x5A5A)
    grid = data.grid

    for y in range(cfg.height):
        for x in range(cfg.width):
            rect = (offset_x + x * tile_size, offset_y + y * tile_size, tile_size, tile_size)
            if grid[y][x] == WALL:
                if _wall_neighbor_exposed(grid, x, y):
                    pygame.draw.rect(surface, WALL_EDGE, rect)
                    if y + 1 < cfg.height and grid[y + 1][x] == FLOOR:
                        pygame.draw.rect(
                            surface,
                            WALL_HIGHLIGHT,
                            (rect[0], rect[1] + tile_size - 2, tile_size, 2),
                        )
                else:
                    pygame.draw.rect(surface, WALL_DEEP, rect)
            else:
                if show_heatmap and (x, y) in data.distances:
                    color = _heatmap_color(data.distances[(x, y)] / max(1, data.max_distance))
                else:
                    roll = rng_noise.random()
                    if roll < 0.22:
                        color = FLOOR_ALT
                    elif roll < 0.36:
                        color = FLOOR_DARK
                    else:
                        color = FLOOR_BASE
                pygame.draw.rect(surface, color, rect)

    if show_rects:
        rect_overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        for rx, ry, rw, rh in data.merged_rects:
            px = offset_x + rx * tile_size
            py = offset_y + ry * tile_size
            pygame.draw.rect(
                rect_overlay,
                (100, 180, 255, 32),
                (px, py, rw * tile_size, rh * tile_size),
            )
            pygame.draw.rect(
                rect_overlay,
                (110, 200, 255, 165),
                (px, py, rw * tile_size, rh * tile_size),
                1,
            )
        surface.blit(rect_overlay, (0, 0))

    if show_contours:
        for (x1, y1), (x2, y2) in data.boundary_segments:
            p1 = (offset_x + x1 * tile_size, offset_y + y1 * tile_size)
            p2 = (offset_x + x2 * tile_size, offset_y + y2 * tile_size)
            pygame.draw.line(surface, (110, 255, 145), p1, p2, 2)

    if show_markers:
        for marker in data.markers:
            mx = offset_x + marker.tile[0] * tile_size + tile_size // 2
            my = offset_y + marker.tile[1] * tile_size + tile_size // 2
            if marker.kind == "enemy":
                color = MARKER_COLORS[f"enemy_{marker.tier}"]
                pygame.draw.circle(surface, color, (mx, my), max(3, tile_size // 2 - 1))
            elif marker.kind == "fungus":
                pygame.draw.circle(
                    surface,
                    MARKER_COLORS["fungus"],
                    (mx, my),
                    max(2, tile_size // 3),
                )
            elif marker.kind == "entrance":
                pygame.draw.circle(surface, MARKER_COLORS["entrance"], (mx, my), max(5, tile_size))
                pygame.draw.circle(surface, BG_COLOR, (mx, my), max(2, tile_size // 2))
            elif marker.kind == "key":
                size = max(5, tile_size)
                pts = [(mx, my - size), (mx + size, my), (mx, my + size), (mx - size, my)]
                pygame.draw.polygon(surface, MARKER_COLORS["key"], pts)
                pygame.draw.polygon(surface, (255, 255, 255), pts, 1)
            elif marker.kind == "chest":
                size = max(5, tile_size)
                box = (mx - size // 2, my - size // 2, size, size)
                pygame.draw.rect(surface, MARKER_COLORS["chest"], box, 0, 2)
                pygame.draw.rect(surface, (255, 240, 180), box, 1, 2)
            elif marker.kind == "campfire":
                pygame.draw.circle(surface, (255, 190, 90), (mx, my), max(5, tile_size))
                pygame.draw.circle(
                    surface,
                    MARKER_COLORS["campfire"],
                    (mx, my),
                    max(3, tile_size // 2),
                )

    _draw_sidebar(surface, data, show_heatmap, show_rects, show_contours, show_markers)
    return surface


def _draw_sidebar(surface, data, show_heatmap, show_rects, show_contours, show_markers):
    """Draw cavern metrics, collider comparison stats, legend, and controls."""
    panel = pygame.Rect(MAP_AREA_WIDTH, 12, SIDEBAR_WIDTH - 12, WINDOW_HEIGHT - 24)
    pygame.draw.rect(surface, PANEL_BG, panel, 0, 10)
    pygame.draw.rect(surface, PANEL_BORDER, panel, 2, 10)

    if not pygame.font.get_init():
        pygame.font.init()
    font_title = pygame.font.SysFont("monospace", 18, bold=True)
    font = pygame.font.SysFont("monospace", 13)

    x = panel.x + 14
    y = panel.y + 14

    def write(text, color=TEXT_MAIN, title=False, gap=20):
        nonlocal y
        surf = (font_title if title else font).render(text, True, color)
        surface.blit(surf, (x, y))
        y += gap

    cfg = data.config
    total_tiles = cfg.width * cfg.height
    floor_pct = (data.floor_count / max(1, total_tiles)) * 100
    rect_ratio = (1.0 - len(data.merged_rects) / max(1, data.raw_wall_tiles)) * 100

    write("CAVERN LAB", ACCENT, title=True, gap=28)
    write(cfg.name, TEXT_MAIN, gap=20)
    write(f"Seed: {data.seed}", TEXT_DIM, gap=18)
    write(f"Grid: {cfg.width}x{cfg.height}  Floor: {floor_pct:.1f}%", TEXT_DIM, gap=18)
    write(f"Fill: {cfg.fill_chance:.2f}  Smooth: {cfg.smoothing_steps}", TEXT_DIM, gap=18)
    write(
        f"Regions: {data.region_count_before_connect} -> 1 (+{data.tunnels_carved} tun)",
        TEXT_DIM,
        gap=18,
    )
    write(f"BFS Max Dist: {data.max_distance}", TEXT_DIM, gap=18)
    write(f"CR Budget   : {cfg.challenge_rating}", ACCENT, gap=24)

    write("COLLIDER COUNTS", ACCENT, gap=20)
    write(f"Raw wall tiles : {data.raw_wall_tiles}", TEXT_MAIN, gap=18)
    write(
        f"Merged rects   : {len(data.merged_rects)} (-{rect_ratio:.0f}%)",
        (110, 200, 255),
        gap=18,
    )
    write(f"Contour segs   : {len(data.boundary_segments)}", (110, 255, 145), gap=26)

    write("LEGEND", ACCENT, gap=20)
    legend = [
        ("Entrance / Exit", MARKER_COLORS["entrance"]),
        ("Seal Key (far)", MARKER_COLORS["key"]),
        ("Chest (alcove)", MARKER_COLORS["chest"]),
        ("Campfire (alcove)", MARKER_COLORS["campfire"]),
        ("Fungus glow", MARKER_COLORS["fungus"]),
        ("Enemy Tier 1", MARKER_COLORS["enemy_1"]),
        ("Enemy Tier 2", MARKER_COLORS["enemy_2"]),
        ("Enemy Tier 3", MARKER_COLORS["enemy_3"]),
    ]
    for label, color in legend:
        pygame.draw.circle(surface, color, (x + 6, y + 7), 5)
        surface.blit(font.render(label, True, TEXT_MAIN), (x + 18, y))
        y += 19

    y += 12
    write("CONTROLS", ACCENT, gap=20)
    controls = [
        "SPACE/R : New seed",
        "1 - 5   : Presets",
        "[ / ]   : Smoothing",
        "- / =   : Fill density",
        f"D : Heatmap  [{'ON' if show_heatmap else 'off'}]",
        f"G : Rects    [{'ON' if show_rects else 'off'}]",
        f"C : Contours [{'ON' if show_contours else 'off'}]",
        f"M : Markers  [{'ON' if show_markers else 'off'}]",
        "S : Save PNG",
        "ESC/Q   : Quit",
    ]
    for line in controls:
        write(line, TEXT_DIM, gap=18)


def export_headless(preset_indices, seeds=None, show_contours=True, show_rects=False):
    """Render selected presets directly to PNGs without opening a window."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    out_dir = os.path.normpath(OUTPUT_DIR)
    os.makedirs(out_dir, exist_ok=True)
    saved = []

    for idx, preset_num in enumerate(preset_indices):
        cfg = PRESETS[max(0, min(len(PRESETS) - 1, preset_num - 1))]
        seed = seeds[idx] if seeds and idx < len(seeds) else (1000 + preset_num * 37)
        data = generate_cavern(cfg, seed=seed)
        surf = render_cavern_surface(
            data,
            show_heatmap=(idx == 1),
            show_rects=show_rects,
            show_contours=show_contours,
            show_markers=True,
        )
        out_path = os.path.join(out_dir, f"preset_{preset_num}_seed_{seed}.png")
        pygame.image.save(surf, out_path)
        saved.append((out_path, data))
        print(
            f"Saved {out_path} | floor={data.floor_count} "
            f"regions={data.region_count_before_connect}->1 "
            f"raw_walls={data.raw_wall_tiles} merged_rects={len(data.merged_rects)} "
            f"contour_segs={len(data.boundary_segments)} max_dist={data.max_distance}"
        )

    pygame.quit()
    return saved


def run_interactive():
    """Open the live interactive cavern tuning window."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("The Caverns — Cavern Lab (Live Generator)")
    clock = pygame.time.Clock()

    preset_idx = 0
    cfg = replace(PRESETS[preset_idx])
    data = generate_cavern(cfg)
    show_heatmap = False
    show_rects = False
    show_contours = True
    show_markers = True
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_r):
                    data = generate_cavern(cfg)
                elif pygame.K_1 <= event.key <= pygame.K_5:
                    preset_idx = event.key - pygame.K_1
                    cfg = replace(PRESETS[preset_idx])
                    data = generate_cavern(cfg)
                elif event.key == pygame.K_d:
                    show_heatmap = not show_heatmap
                elif event.key == pygame.K_g:
                    show_rects = not show_rects
                elif event.key == pygame.K_c:
                    show_contours = not show_contours
                elif event.key == pygame.K_m:
                    show_markers = not show_markers
                elif event.key == pygame.K_LEFTBRACKET:
                    cfg = replace(cfg, smoothing_steps=max(0, cfg.smoothing_steps - 1))
                    data = generate_cavern(cfg, seed=data.seed)
                elif event.key == pygame.K_RIGHTBRACKET:
                    cfg = replace(cfg, smoothing_steps=min(10, cfg.smoothing_steps + 1))
                    data = generate_cavern(cfg, seed=data.seed)
                elif event.key == pygame.K_MINUS:
                    cfg = replace(cfg, fill_chance=round(max(0.25, cfg.fill_chance - 0.02), 2))
                    data = generate_cavern(cfg, seed=data.seed)
                elif event.key == pygame.K_EQUALS:
                    cfg = replace(cfg, fill_chance=round(min(0.65, cfg.fill_chance + 0.02), 2))
                    data = generate_cavern(cfg, seed=data.seed)
                elif event.key == pygame.K_s:
                    out_dir = os.path.normpath(OUTPUT_DIR)
                    os.makedirs(out_dir, exist_ok=True)
                    path = os.path.join(out_dir, f"cavern_seed_{data.seed}.png")
                    pygame.image.save(screen, path)
                    print(f"Saved snapshot: {path}")

        frame = render_cavern_surface(
            data,
            show_heatmap=show_heatmap,
            show_rects=show_rects,
            show_contours=show_contours,
            show_markers=show_markers,
        )
        screen.blit(frame, (0, 0))
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


def main():
    """CLI entrypoint for interactive Cavern Lab or headless PNG export."""
    parser = argparse.ArgumentParser(description="Interactive Cavern Lab tool.")
    parser.add_argument("--headless", action="store_true", help="Export PNG previews headlessly.")
    parser.add_argument(
        "--presets",
        nargs="+",
        type=int,
        default=[1, 2, 3],
        help="Preset indices (1-5) to export in headless mode.",
    )
    parser.add_argument(
        "--seeds",
        nargs="*",
        type=int,
        default=None,
        help="Optional explicit seeds matching --presets.",
    )
    parser.add_argument("--rects", action="store_true", help="Overlay greedy-merged rects.")
    parser.add_argument("--no-contours", action="store_true", help="Hide boundary contours.")
    args = parser.parse_args()

    if args.headless:
        export_headless(
            args.presets,
            seeds=args.seeds,
            show_contours=not args.no_contours,
            show_rects=args.rects,
        )
    else:
        run_interactive()


if __name__ == "__main__":
    main()
