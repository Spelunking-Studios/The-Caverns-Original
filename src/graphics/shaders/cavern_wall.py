"""ModernGL GPU shader baker for dark, layered procedural cavern walls."""

from collections import deque
import os

import moderngl
import numpy as np
import pygame

from src.core import config

_SHADER_DIR = os.path.dirname(os.path.realpath(__file__))
_CAVERN_WALL_FRAG_PATH = os.path.join(_SHADER_DIR, "cavern_wall.frag")
if not os.path.isfile(_CAVERN_WALL_FRAG_PATH):
    _CAVERN_WALL_FRAG_PATH = os.path.join(
        config.BASE_PATH,
        "src",
        "graphics",
        "shaders",
        "cavern_wall.frag",
    )

_FULLSCREEN_VERT = """
#version 330 core
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""


def _compute_wall_depth_field(grid, max_depth=8):
    """Return a float32 [H, W] array with normalized distance inside WALL tiles."""
    height = len(grid)
    width = len(grid[0])
    dist = np.full((height, width), -1, dtype=np.int32)
    queue = deque()

    # Seed every floor tile at distance 0 so adjacent walls measure inward depth.
    for y in range(height):
        for x in range(width):
            if grid[y][x] == 0:
                dist[y, x] = 0
                queue.append((x, y))

    while queue:
        cx, cy = queue.popleft()
        cur = int(dist[cy, cx])
        if cur >= max_depth:
            continue
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < width and 0 <= ny < height and dist[ny, nx] == -1:
                dist[ny, nx] = cur + 1
                queue.append((nx, ny))

    # Unreached deep interior tiles get full normalized depth.
    dist[dist == -1] = max_depth
    return np.clip(dist.astype(np.float32) / float(max_depth), 0.0, 1.0)


def render_cavern_with_shader(data, tile_size=48, pixel_scale=2.0, ctx=None):
    """Bake a CavernData grid using the crisp fine-pixel GLSL rock wall shader.

    Runs once at room load on the GPU (via a standalone ModernGL context if
    `ctx` is None) and returns a standard `pygame.Surface`.
    """
    cfg = data.config
    grid = data.grid
    out_w = cfg.width * tile_size
    out_h = cfg.height * tile_size

    # Render at native art-pixel resolution for 4x speed & razor-sharp square pixels.
    scale = max(1, int(round(pixel_scale)))
    render_w = max(1, out_w // scale)
    render_h = max(1, out_h // scale)
    render_tile = float(tile_size) / float(scale)

    owns_ctx = ctx is None
    if owns_ctx:
        ctx = moderngl.create_standalone_context()

    try:
        with open(_CAVERN_WALL_FRAG_PATH, "r", encoding="utf-8") as handle:
            frag_src = handle.read()

        program = ctx.program(
            vertex_shader=_FULLSCREEN_VERT,
            fragment_shader=frag_src,
        )

        # Prepare single-channel mask and wall-depth textures.
        mask_arr = (np.array(grid, dtype=np.float32) * 255.0).astype(np.uint8)
        depth_arr = (_compute_wall_depth_field(grid) * 255.0).astype(np.uint8)

        mask_tex = ctx.texture((cfg.width, cfg.height), 1, mask_arr.tobytes())
        mask_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        mask_tex.repeat_x = False
        mask_tex.repeat_y = False

        depth_tex = ctx.texture((cfg.width, cfg.height), 1, depth_arr.tobytes())
        depth_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        depth_tex.repeat_x = False
        depth_tex.repeat_y = False

        mask_tex.use(location=0)
        depth_tex.use(location=1)

        program["u_mask"].value = 0
        program["u_depth"].value = 1
        program["u_resolution"].value = (float(render_w), float(render_h))
        program["u_grid_size"].value = (float(cfg.width), float(cfg.height))
        program["u_tile_size"].value = render_tile
        program["u_pixel_scale"].value = 1.0
        program["u_seed"].value = float(data.seed % 10000)

        quad = np.array(
            [
                -1.0, -1.0,
                1.0, -1.0,
                -1.0, 1.0,
                -1.0, 1.0,
                1.0, -1.0,
                1.0, 1.0,
            ],
            dtype="f4",
        )
        vbo = ctx.buffer(quad.tobytes())
        vao = ctx.simple_vertex_array(program, vbo, "in_pos")

        prev_viewport = ctx.viewport
        prev_fbo = ctx.fbo
        fbo_tex = ctx.texture((render_w, render_h), 4)
        fbo = ctx.framebuffer(color_attachments=[fbo_tex])
        fbo.use()
        ctx.viewport = (0, 0, render_w, render_h)
        vao.render(moderngl.TRIANGLES)

        raw = fbo.read(components=3, alignment=1)
        native_surface = pygame.image.frombuffer(raw, (render_w, render_h), "RGB").copy()

        # Restore prior OpenGL framebuffer/viewport when sharing the display context.
        if prev_fbo is not None:
            prev_fbo.use()
        ctx.viewport = prev_viewport

        fbo.release()
        fbo_tex.release()
        vao.release()
        vbo.release()
        depth_tex.release()
        mask_tex.release()
        program.release()

        surface = (
            pygame.transform.scale(native_surface, (out_w, out_h))
            if scale > 1
            else native_surface
        )
        # Convert to the opaque display pixel format so viewport blits are pure memory copies.
        if pygame.display.get_surface() is not None:
            surface = surface.convert()
        return surface
    finally:
        if owns_ctx:
            ctx.release()
