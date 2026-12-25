#version 330 core

in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_mask;       // R = 1.0 for WALL, 0.0 for FLOOR
uniform sampler2D u_depth;      // R = normalized inward wall distance [0..1]
uniform vec2 u_resolution;      // output surface size in pixels
uniform vec2 u_grid_size;       // cavern dimensions in tiles
uniform float u_tile_size;      // world pixels per tile
uniform float u_pixel_scale;    // world pixels per crisp art pixel (e.g. 2.0)
uniform float u_seed;           // deterministic seed offset

// ---- Deterministic Hashes & Value Noise ----

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx + u_seed * 0.37) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float value_noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);

    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
    float value = 0.0;
    float amp = 0.5;
    mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
    for (int i = 0; i < 4; i++) {
        value += amp * value_noise(p);
        p = rot * p * 2.05 + vec2(11.3, 7.1);
        amp *= 0.5;
    }
    return value;
}

float ridged_fbm(vec2 p) {
    float value = 0.0;
    float amp = 0.5;
    for (int i = 0; i < 3; i++) {
        float n = value_noise(p);
        n = 1.0 - abs(n * 2.0 - 1.0);
        value += amp * n * n;
        p = p * 2.2 + vec2(5.7, 9.2);
        amp *= 0.5;
    }
    return value;
}

// ---- 4x4 Ordered Bayer Dither (0..1) for crisp stepped shading ----

float bayer4x4(vec2 cell) {
    int x = int(mod(cell.x, 4.0));
    int y = int(mod(cell.y, 4.0));
    int idx = x + y * 4;
    if (idx == 0)  return  0.0 / 16.0;
    if (idx == 1)  return  8.0 / 16.0;
    if (idx == 2)  return  2.0 / 16.0;
    if (idx == 3)  return 10.0 / 16.0;
    if (idx == 4)  return 12.0 / 16.0;
    if (idx == 5)  return  4.0 / 16.0;
    if (idx == 6)  return 14.0 / 16.0;
    if (idx == 7)  return  6.0 / 16.0;
    if (idx == 8)  return  3.0 / 16.0;
    if (idx == 9)  return 11.0 / 16.0;
    if (idx == 10) return  1.0 / 16.0;
    if (idx == 11) return  9.0 / 16.0;
    if (idx == 12) return 15.0 / 16.0;
    if (idx == 13) return  7.0 / 16.0;
    if (idx == 14) return 13.0 / 16.0;
    return 5.0 / 16.0;
}

// Sample the organic warped mask at an arbitrary quantized art-pixel coordinate.
float sample_warped_mask(vec2 art_px, float art_tile) {
    vec2 tile_pos = art_px / art_tile;
    vec2 base_uv = (art_px * u_pixel_scale) / u_resolution;
    // Domain warp gives organic chipped cave silhouettes instead of boxy tiles.
    float wx = (fbm(tile_pos * 1.45) - 0.5) * 0.44;
    float wy = (fbm(tile_pos * 1.45 + vec2(43.2, 17.8)) - 0.5) * 0.44;
    // Subtle 1-pixel micro-chipping along the boundary
    float chip = (hash21(floor(art_px * 0.5)) - 0.5) * 0.08;
    vec2 uv = clamp(base_uv + (vec2(wx, wy) + chip) / u_grid_size, 0.0, 1.0);
    return texture(u_mask, uv).r;
}

bool is_wall_at(vec2 art_px, float art_tile) {
    return sample_warped_mask(art_px, art_tile) >= 0.49;
}

void main() {
    // Snap everything to a crisp fine-pixel grid (Rain World high-res pixel look).
    vec2 art_px = floor((v_uv * u_resolution) / u_pixel_scale);
    float art_tile = u_tile_size / u_pixel_scale;
    vec2 tile_pos = art_px / art_tile;
    float bayer = bayer4x4(art_px);

    // Sample wall state & 1-pixel neighbors for razor-sharp pixel outlines/rims.
    bool wall_here = is_wall_at(art_px, art_tile);
    bool wall_n = is_wall_at(art_px + vec2( 0.0, -1.0), art_tile);
    bool wall_s = is_wall_at(art_px + vec2( 0.0,  1.0), art_tile);
    bool wall_e = is_wall_at(art_px + vec2( 1.0,  0.0), art_tile);
    bool wall_w = is_wall_at(art_px + vec2(-1.0,  0.0), art_tile);
    bool wall_n2 = is_wall_at(art_px + vec2(0.0, -2.0), art_tile);
    bool wall_s2 = is_wall_at(art_px + vec2(0.0,  2.0), art_tile);
    bool wall_e2 = is_wall_at(art_px + vec2(2.0,  0.0), art_tile);
    bool wall_w2 = is_wall_at(art_px + vec2(-2.0, 0.0), art_tile);

    // ---- Rain World-inspired muted slate / ash / iron palette (discrete bands) ----
    vec3 col_ink        = vec3(0.032, 0.034, 0.048);
    vec3 col_abyss      = vec3(0.055, 0.060, 0.082);
    vec3 col_wall_dark  = vec3(0.095, 0.105, 0.135);
    vec3 col_wall_mid   = vec3(0.155, 0.168, 0.202);
    vec3 col_wall_hi    = vec3(0.245, 0.265, 0.305);
    vec3 col_rim        = vec3(0.370, 0.400, 0.445);
    vec3 col_warm_rust  = vec3(0.225, 0.175, 0.165);
    vec3 col_moss_dark  = vec3(0.125, 0.160, 0.155);

    vec3 col_floor_deep = vec3(0.085, 0.080, 0.100);
    vec3 col_floor_dark = vec3(0.135, 0.125, 0.148);
    vec3 col_floor_mid  = vec3(0.190, 0.172, 0.192);
    vec3 col_floor_hi   = vec3(0.255, 0.228, 0.242);
    vec3 col_rubble     = vec3(0.310, 0.290, 0.305);

    if (!wall_here) {
        // ---- Crisp Busy Pixel Floor (no grid artifacts) ----
        float macro = fbm(tile_pos * 0.58 + vec2(13.7, 29.1));
        float patch_noise = fbm(art_px * 0.045 + vec2(71.3, 19.7));
        float grit = hash21(art_px);
        float pebble_clump = hash21(floor(art_px * 0.5) + vec2(9.1, 4.3));
        float cracks = ridged_fbm(tile_pos * 2.7 + vec2(macro * 0.6, 9.0));

        // Slightly calmer fine-pixel variation while keeping the exact palette
        float tone = macro * 0.65 + patch_noise * 0.35;
        float dither_bias = (grit - 0.5) * 0.075 + (pebble_clump - 0.5) * 0.06;
        vec3 floor_col = col_floor_dark;
        if (tone + dither_bias > 0.65) {
            floor_col = mix(col_floor_mid, col_floor_hi, 0.72);
        } else if (tone + dither_bias > 0.42) {
            floor_col = col_floor_mid;
        } else if (tone + dither_bias < 0.24) {
            floor_col = mix(col_floor_deep, col_floor_dark, 0.55);
        }

        // Subtle fine-pixel speckles & sparse pebbles (less noisy/dirty)
        if (grit > 0.985 && pebble_clump > 0.62) {
            floor_col = mix(col_floor_hi, col_rubble, 0.75);
        } else if (grit > 0.945) {
            floor_col = mix(floor_col, col_floor_hi, 0.55);
        } else if (grit < 0.055) {
            floor_col = mix(floor_col, col_floor_deep, 0.60);
        }

        // Softer hairline floor fractures
        if (cracks > 0.90) {
            floor_col = col_floor_deep;
        } else if (cracks > 0.84 && grit > 0.65) {
            floor_col = mix(floor_col, col_floor_deep, 0.55);
        }

        // Tiny scattered pebbles directly near walls (debris fallen off rock faces)
        float raw_near = sample_warped_mask(art_px, art_tile);
        bool near_wall_1 = wall_n || wall_s || wall_e || wall_w;
        bool near_wall_2 = near_wall_1 || wall_n2 || wall_s2 || wall_e2 || wall_w2;

        // Crisp stepped shadow bands (no soft blurry AO!)
        float shadow_d = 0.0;
        if (is_wall_at(art_px + vec2(0.0, -3.0), art_tile) ||
            is_wall_at(art_px + vec2(0.0, -4.0), art_tile) ||
            is_wall_at(art_px + vec2(-2.0, -2.0), art_tile)) {
            shadow_d = 0.55;
        }
        if (is_wall_at(art_px + vec2(0.0, -2.0), art_tile) ||
            is_wall_at(art_px + vec2(-1.0, -1.0), art_tile)) {
            shadow_d = 0.78;
        }
        if (raw_near > 0.34 && near_wall_2) {
            shadow_d = max(shadow_d, 0.35);
        }

        // Apply stepped Bayer-dithered floor shadow
        if (shadow_d > 0.0) {
            if (bayer < shadow_d * 0.55) {
                floor_col = col_ink;
            } else if (bayer < shadow_d) {
                floor_col = col_floor_deep;
            }
        }

        // Hard 1px dark ambient-occlusion rim touching the wall base
        if (near_wall_1) {
            floor_col = (wall_n && grit > 0.35) ? col_ink : col_floor_deep;
        } else if (raw_near > 0.30 && grit > 0.945) {
            floor_col = col_rubble;
        }

        fragColor = vec4(floor_col, 1.0);
        return;
    }

    // ---- Crisp Stratified Rain World-Style Cavern Wall ----
    vec2 warped_uv = clamp(
        (art_px * u_pixel_scale) / u_resolution
        + vec2(
            (fbm(tile_pos * 1.45) - 0.5) * 0.44,
            (fbm(tile_pos * 1.45 + vec2(43.2, 17.8)) - 0.5) * 0.44
        ) / u_grid_size,
        0.0,
        1.0
    );
    float wall_depth = texture(u_depth, warped_uv).r;

    // Geology: warped horizontal rock strata + jagged vertical rain/fracture streaks
    float macro_warp = fbm(tile_pos * 0.48 + vec2(3.1, 19.4));
    float mid_warp = fbm(art_px * 0.055);
    float strata_y = tile_pos.y * 2.4 + macro_warp * 2.3 + mid_warp * 0.65;
    float layer_id = floor(strata_y * 2.0);
    float layer_frac = fract(strata_y * 2.0);
    float layer_tone = hash21(vec2(layer_id * 1.7, floor(tile_pos.x * 0.35 + macro_warp)));

    // Vertical weathering streaks & stalactite drips
    float streak_n = value_noise(vec2(art_px.x * 0.48, art_px.y * 0.06));
    float cracks = ridged_fbm(tile_pos * 3.0 + vec2(macro_warp * 0.9, 0.0));
    float grit = hash21(art_px);
    float cluster_grit = hash21(floor(art_px * 0.5));

    // Base discrete slate band (blended slightly for lower contrast)
    vec3 wall_col = col_wall_mid;
    float band_val = layer_tone * 0.60 + mid_warp * 0.40 + (bayer - 0.5) * 0.10;
    if (band_val < 0.34) {
        wall_col = mix(col_wall_dark, col_wall_mid, 0.35);
    } else if (band_val > 0.72) {
        wall_col = mix(col_wall_mid, col_wall_hi, 0.75);
    }

    // Subtle rusty mineral veins & damp moss speckles on select layers
    float rust_patch = fbm(vec2(tile_pos.x * 0.9, strata_y * 0.75));
    if (rust_patch > 0.70 && (grit > 0.42 || bayer > 0.52)) {
        wall_col = mix(wall_col, col_warm_rust, 0.70);
    }
    float moss_patch = fbm(tile_pos * 1.6 + vec2(27.0, 61.0));
    if (moss_patch > 0.72 && wall_depth < 0.25 && bayer > 0.42) {
        wall_col = mix(wall_col, col_moss_dark, 0.72);
    }

    // Softer horizontal rock-plate ledge seams + gentle ridge highlight
    if (layer_frac < 0.11) {
        wall_col = (grit > 0.30) ? col_abyss : col_wall_dark;
    } else if (layer_frac < 0.22 && grit > 0.35) {
        wall_col = mix(wall_col, col_wall_hi, 0.65);
    }

    // Gentler vertical weathering drip streaks
    if (streak_n > 0.81 && grit > 0.42) {
        wall_col = mix(wall_col, col_wall_dark, 0.65);
    } else if (streak_n < 0.14 && grit > 0.68) {
        wall_col = mix(wall_col, col_wall_hi, 0.50);
    }

    // Cleaner fine-pixel mineral grit (less salt-and-pepper contrast)
    if (grit > 0.968 && cluster_grit > 0.5) {
        wall_col = mix(wall_col, col_rim, 0.58);
    } else if (grit < 0.055) {
        wall_col = mix(wall_col, col_abyss, 0.68);
    } else if (grit < 0.15) {
        wall_col = mix(wall_col, col_wall_dark, 0.55);
    }

    // Hairline rock fractures blended slightly softer into the stone
    if (cracks > 0.83) {
        wall_col = mix(col_ink, col_abyss, 0.45);
    } else if (cracks > 0.75 && grit > 0.52) {
        wall_col = mix(wall_col, col_abyss, 0.55);
    }

    // Stepped Bayer-dithered falloff into deep interior obsidian rock
    float depth_dither = wall_depth * 1.35 + (bayer - 0.5) * 0.22;
    if (depth_dither > 0.74) {
        wall_col = (grit > 0.92 && layer_frac < 0.26) ? col_wall_dark : col_ink;
    } else if (depth_dither > 0.48) {
        wall_col = (layer_frac < 0.16 || cracks > 0.74) ? col_ink : col_abyss;
    } else if (depth_dither > 0.30 && bayer < 0.45) {
        wall_col = col_wall_dark;
    }

    // Crisp outer silhouette edge pixels (zero softness!)
    bool exposed_cardinal = !wall_n || !wall_s || !wall_e || !wall_w;
    bool exposed_south = !wall_s;
    bool exposed_south2 = !wall_s2;

    if (exposed_cardinal) {
        // Hard 1-pixel ink outline right around every stone silhouette edge
        wall_col = col_ink;
    } else if (exposed_south2) {
        // Crisp stepped slate cliff-lip highlight facing downward into the room
        wall_col = (grit > 0.18) ? col_rim : col_wall_hi;
    } else if (!wall_n2 || !wall_e2 || !wall_w2) {
        // Subtle 1-pixel inner bevel highlight along side/top edges
        wall_col = (bayer > 0.30) ? col_wall_hi : col_wall_mid;
    } else if (exposed_south) {
        wall_col = col_rim;
    }

    // Keep an occasional bright chipped corner sparkle on top of south rims
    if (exposed_south2 && !wall_e2 && grit > 0.4) {
        wall_col = col_rim;
    }

    fragColor = vec4(wall_col, 1.0);
}
