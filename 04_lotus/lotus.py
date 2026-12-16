# Watermark ID: @iamizuku2000-stack
import math
import os
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 16
FPS = 60
DURATION = 24.0
BG = (0, 0, 0)
RAMP = " .,:;irsXA253hMHGS#9B&@"
ANIMATION_SPEED = 0.5
DIGITS = np.array(list("0123456789"))
PETAL_COUNT = 18
WATERMARK = "@iamizuku2000-stack"
GLYPHS = {}


def smoothstep(start, end, value):
    amount = np.clip((value - start) / (end - start), 0.0, 1.0)
    return amount * amount * (3.0 - 2.0 * amount)


def build_geometry():
    petals = []
    u_grid, v_grid = np.meshgrid(
        np.linspace(0.012, 1.0, 48),
        np.linspace(-1.0, 1.0, 19),
        indexing="ij",
    )
    layers = (
        (6, 1.12, 0.43, 0.00),
        (7, 0.91, 0.35, math.pi / 7),
        (5, 0.67, 0.27, math.pi / 5),
    )
    for tier, (count, length, width, phase) in enumerate(layers):
        for index in range(count):
            size = u_grid.size
            petals.append(
                (
                    u_grid.ravel(),
                    v_grid.ravel(),
                    np.full(size, phase + 2 * math.pi * index / count),
                    np.full(size, length),
                    np.full(size, width),
                    np.full(size, tier),
                    np.arange(size, dtype=np.int32) + tier * 100_000 + index * size,
                )
            )
    petal_arrays = tuple(np.concatenate(group) for group in zip(*petals))

    leaf_rng = np.random.default_rng(411)
    leaf_count = 9000
    leaf_angle = leaf_rng.uniform(0, 2 * math.pi, leaf_count)
    leaf_radius = np.sqrt(leaf_rng.random(leaf_count))
    notch_angle = np.angle(np.exp(1j * leaf_angle))
    leaf_visible = ~((np.abs(notch_angle) < 0.20) & (leaf_radius > 0.28))
    leaf_arrays = (
        leaf_angle[leaf_visible],
        leaf_radius[leaf_visible],
        np.arange(leaf_count, dtype=np.int32)[leaf_visible] + 1_000_000,
    )

    pollen_count = 1800
    pollen_index = np.arange(pollen_count)
    pollen_angle = pollen_index * 2.39996323
    pollen_radius = np.sqrt((pollen_index + 0.5) / pollen_count) * 0.22
    pollen_ids = pollen_index + 2_000_000

    return petal_arrays, leaf_arrays, (pollen_angle, pollen_radius, pollen_ids)


def glyph(font, character, color):
    key = (character, color)
    if key not in GLYPHS:
        GLYPHS[key] = font.render(character, True, color)
    return GLYPHS[key]


def frontmost_cells(cell_ids, depths, point_indices, cell_count):
    max_depth = np.full(cell_count, -np.inf)
    np.maximum.at(max_depth, cell_ids, depths)
    frontmost = depths == max_depth[cell_ids]
    sentinel = np.iinfo(np.int32).max
    selected_by_cell = np.full(cell_count, sentinel, dtype=np.int32)
    np.minimum.at(selected_by_cell, cell_ids[frontmost], point_indices[frontmost])
    cells = np.flatnonzero(selected_by_cell != sentinel)
    return cells, selected_by_cell[cells]


def draw_scene(screen, font, small_font, geometry, elapsed):
    petal_data, leaf_data, pollen_data = geometry
    growth = float(smoothstep(0.0, 7.0, elapsed))
    opening = float(smoothstep(3.0, 10.0, elapsed))
    opening *= 1.0 - float(smoothstep(19.0, 24.0, elapsed))
    stem_height = 1.72 * growth

    u, v, theta, length, width, tier, petal_ids = petal_data
    radial = growth * (0.025 + u * length * (0.10 + 0.90 * opening))
    cross = v * width * np.sin(math.pi * u) ** 0.72 * growth
    petal_x = radial * np.cos(theta) - cross * np.sin(theta)
    petal_z = radial * np.sin(theta) + cross * np.cos(theta)
    petal_y = stem_height + growth * (
        u * length * (1.0 - opening) * 0.82
        + opening * (0.34 * np.sin(math.pi * u) - 0.28 * u**2)
    )
    petal_points = np.column_stack((petal_x, petal_y, petal_z))

    base = np.array(
        [[190, 48, 102], [218, 91, 128], [226, 130, 137]], dtype=np.float32
    )[tier]
    tips = np.array(
        [[255, 226, 207], [255, 231, 211], [255, 241, 197]], dtype=np.float32
    )[tier]
    petal_colors = base * (1.0 - u[:, None] * 0.75) + tips * (u[:, None] * 0.75)
    vein_shading = 0.84 + 0.16 * np.cos(v * 4.0 + u * 5.0)
    petal_colors *= (
        (0.78 + 0.22 * (1.0 - np.abs(v))) * vein_shading
    )[:, None]

    leaf_theta, leaf_rho, leaf_ids = leaf_data
    leaf_radius = growth * 1.12 * leaf_rho
    leaf_x = leaf_radius * np.cos(leaf_theta)
    leaf_z = leaf_radius * np.sin(leaf_theta)
    leaf_y = growth * (0.20 + 0.035 * np.sin(leaf_theta * 7.0) * leaf_rho)
    leaf_points = np.column_stack((leaf_x, leaf_y, leaf_z))
    leaf_shade = 0.65 + 0.35 * np.cos(leaf_theta * 9.0) ** 2
    leaf_shade *= 0.82 + 0.18 * leaf_rho
    leaf_colors = np.column_stack(
        (24 + 24 * leaf_shade, 92 + 96 * leaf_shade, 22 + 28 * leaf_shade)
    )

    stem_t = np.linspace(0.0, 1.0, 500)
    stem_sway = 0.035 * np.sin(elapsed * 0.8)
    stem_points = np.column_stack(
        (
            stem_sway * np.sin(stem_t * math.pi),
            stem_t * stem_height,
            0.025 * np.cos(stem_t * math.pi),
        )
    )
    stem_colors = np.column_stack(
        (
            np.full(stem_t.size, 42),
            105 + 78 * stem_t,
            42 + 38 * stem_t,
        )
    )
    stem_ids = np.arange(stem_t.size, dtype=np.int32) + 3_000_000

    pollen_angle, pollen_radius, pollen_ids = pollen_data
    pollen_x = pollen_radius * np.cos(pollen_angle)
    pollen_z = pollen_radius * np.sin(pollen_angle)
    pollen_y = stem_height + growth * (0.075 + 0.06 * (1.0 - pollen_radius / 0.22))
    pollen_points = np.column_stack((pollen_x, pollen_y, pollen_z))
    pollen_colors = np.column_stack(
        (
            np.full(pollen_radius.size, 255),
            165 + 80 * (1.0 - pollen_radius / 0.22),
            45 + 110 * (1.0 - pollen_radius / 0.22),
        )
    )

    water_angle = np.linspace(0.0, 2 * math.pi, 700, endpoint=False)
    ripple_phase = (elapsed * 0.24) % 1.0
    ring_radii = np.repeat((0.48 + ripple_phase, 0.78 + ripple_phase, 1.08 + ripple_phase), water_angle.size) * growth
    ring_angles = np.tile(water_angle, 3)
    ring_points = np.column_stack(
        (
            ring_radii * np.cos(ring_angles),
            np.full(ring_radii.size, 0.015),
            ring_radii * np.sin(ring_angles),
        )
    )
    ring_colors = np.tile(np.array([[18, 70, 120]], dtype=np.float32), (ring_radii.size, 1))
    ring_ids = np.arange(ring_radii.size, dtype=np.int32) + 4_000_000

    points = np.concatenate(
        (petal_points, leaf_points, stem_points, pollen_points, ring_points)
    )
    colors = np.concatenate(
        (petal_colors, leaf_colors, stem_colors, pollen_colors, ring_colors)
    )
    point_ids = np.concatenate(
        (petal_ids, leaf_ids, stem_ids, pollen_ids, ring_ids)
    )

    camera_azimuth = elapsed * (2 * math.pi / DURATION)
    camera_pitch = 0.78 + 0.08 * math.sin(camera_azimuth)
    camera_distance = 4.8 + 0.14 * math.sin(camera_azimuth)
    cos_azimuth, sin_azimuth = math.cos(camera_azimuth), math.sin(camera_azimuth)
    cos_pitch, sin_pitch = math.cos(camera_pitch), math.sin(camera_pitch)
    camera_x = points[:, 0] * cos_azimuth - points[:, 2] * sin_azimuth
    camera_depth = points[:, 0] * sin_azimuth + points[:, 2] * cos_azimuth
    camera_y = points[:, 1] * cos_pitch - camera_depth * sin_pitch
    camera_depth = points[:, 1] * sin_pitch + camera_depth * cos_pitch
    focal_length = 1020.0
    perspective = focal_length / np.maximum(camera_distance - camera_depth, 1.2)
    screen_x = W * 0.5 + camera_x * perspective
    screen_y = H * 0.72 - camera_y * perspective
    cell_x = (screen_x / font.size("M")[0]).astype(int)
    cell_y = (screen_y / font.get_linesize()).astype(int)
    cell_width = W // font.size("M")[0]
    cell_height = H // font.get_linesize()
    visible = (
        (cell_x >= 0)
        & (cell_x < cell_width)
        & (cell_y >= 0)
        & (cell_y < cell_height)
    )
    ids = cell_y[visible] * cell_width + cell_x[visible]
    visible_indices = np.flatnonzero(visible)
    unique_cells, selected = frontmost_cells(
        ids, camera_depth[visible], visible_indices, cell_width * cell_height
    )

    light = np.clip(0.82 + 0.18 * np.sin(points[selected, 1] * 3.0), 0.68, 1.0)
    rgb = np.clip(colors[selected] * light[:, None], 0, 255).astype(np.int32)
    rgb = (rgb // 8) * 8
    ramp = np.array(list(RAMP))
    chars = ramp[np.clip((light * (len(RAMP) - 1)).astype(int), 0, len(RAMP) - 1)]
    numeric = point_ids[selected] % 9 == 0
    chars[numeric] = DIGITS[point_ids[selected][numeric] % len(DIGITS)]

    screen.fill(BG)
    blits = []
    for cell, char, color in zip(unique_cells, chars, rgb):
        if char == " ":
            continue
        row, col = divmod(int(cell), cell_width)
        tint = tuple(int(channel) for channel in color)
        blits.append((glyph(font, str(char), tint), (col * font.size("M")[0], row * font.get_linesize())))

    hud = f"NO. 004   LOTUS   /   GROWTH {int(growth * 100):03d}%   /   PETALS {PETAL_COUNT:02d}"
    blits.append((glyph(font, hud, (125, 205, 225)), (24, 20)))
    label = "L O T U S"
    label_x = cell_width // 2 - len(label) // 2
    for index, character in enumerate(label):
        blits.append(
            (
                glyph(font, character, (255, 230, 245)),
                ((label_x + index) * font.size("M")[0], (cell_height - 5) * font.get_linesize()),
            )
        )
    blits.append((glyph(small_font, WATERMARK, (110, 150, 195)), (24, H - 20)))
    screen.blits(blits, doreturn=False)
def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Lotus - growing ASCII art")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    small_font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew", 12
    )
    geometry = build_geometry()
    clock = pygame.time.Clock()
    start = time.perf_counter()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                if event.key == pygame.K_SPACE:
                    start = time.perf_counter()

        elapsed = ((time.perf_counter() - start) * ANIMATION_SPEED) % DURATION
        draw_scene(screen, font, small_font, geometry, elapsed)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
