import math
import os
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 16
FPS = 60
DURATION = 14.0
BG = (0, 0, 0)
RAMP = " .,:;irsXA253hMHGS#9B&@"
DIGITS = np.array(list("0123456789"))
PETAL_COUNT = 27
GLYPHS = {}


def smoothstep(start, end, value):
    amount = np.clip((value - start) / (end - start), 0.0, 1.0)
    return amount * amount * (3.0 - 2.0 * amount)


def build_geometry():
    petals = []
    u_grid, v_grid = np.meshgrid(
        np.linspace(0.015, 1.0, 52),
        np.linspace(-1.0, 1.0, 19),
        indexing="ij",
    )
    layers = (
        (9, 1.00, 0.31, 0.00),
        (10, 0.78, 0.25, math.pi / 10),
        (8, 0.57, 0.20, math.pi / 8),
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

    leaf_u, leaf_v = np.meshgrid(
        np.linspace(0.015, 1.0, 52),
        np.linspace(-1.0, 1.0, 13),
        indexing="ij",
    )
    leaves = []
    for index in range(3):
        size = leaf_u.size
        leaves.append(
            (
                leaf_u.ravel(),
                leaf_v.ravel(),
                np.full(size, 2 * math.pi * index / 3 + math.pi / 6),
                np.arange(size, dtype=np.int32) + 1_000_000 + index * size,
            )
        )
    leaf_arrays = tuple(np.concatenate(group) for group in zip(*leaves))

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


def draw_scene(screen, font, geometry, elapsed):
    petal_data, leaf_data, pollen_data = geometry
    growth = float(smoothstep(0.0, 4.5, elapsed))
    opening = float(smoothstep(1.6, 6.2, elapsed))
    opening *= 1.0 - float(smoothstep(11.5, 14.0, elapsed))
    stem_height = 1.72 * growth

    u, v, theta, length, width, tier, petal_ids = petal_data
    radial = growth * (0.025 + u * length * (0.12 + 0.88 * opening))
    cross = v * width * np.sin(math.pi * u) ** 0.8 * growth
    petal_x = radial * np.cos(theta) - cross * np.sin(theta)
    petal_z = radial * np.sin(theta) + cross * np.cos(theta)
    petal_y = stem_height + growth * (
        u * length * (1.0 - opening) * 0.74
        + opening * (0.25 * np.sin(math.pi * u) - 0.31 * u**2)
    )
    petal_points = np.column_stack((petal_x, petal_y, petal_z))

    base = np.array(
        [[235, 45, 145], [248, 75, 170], [255, 125, 165]], dtype=np.float32
    )[tier]
    tips = np.array(
        [[255, 185, 225], [255, 205, 225], [255, 235, 175]], dtype=np.float32
    )[tier]
    petal_colors = base * (1.0 - u[:, None] * 0.75) + tips * (u[:, None] * 0.75)
    petal_colors *= (0.78 + 0.22 * (1.0 - np.abs(v)))[:, None]

    leaf_u, leaf_v, leaf_theta, leaf_ids = leaf_data
    leaf_radius = growth * (0.10 + leaf_u * 1.02)
    leaf_cross = leaf_v * 0.30 * np.sin(math.pi * leaf_u) * growth
    leaf_x = leaf_radius * np.cos(leaf_theta) - leaf_cross * np.sin(leaf_theta)
    leaf_z = leaf_radius * np.sin(leaf_theta) + leaf_cross * np.cos(leaf_theta)
    leaf_y = growth * (0.22 + 0.12 * np.sin(math.pi * leaf_u) - 0.15 * leaf_u)
    leaf_points = np.column_stack((leaf_x, leaf_y, leaf_z))
    leaf_shade = 0.70 + 0.30 * (1.0 - np.abs(leaf_v))
    leaf_colors = np.column_stack(
        (35 + 25 * leaf_shade, 145 + 105 * leaf_shade, 95 + 120 * leaf_shade)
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
            np.full(stem_t.size, 55),
            125 + 85 * stem_t,
            90 + 70 * stem_t,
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
    ring_radii = np.repeat((0.55, 0.82, 1.10), water_angle.size) * growth
    ring_angles = np.tile(water_angle, 3)
    ring_points = np.column_stack(
        (
            ring_radii * np.cos(ring_angles),
            np.full(ring_radii.size, 0.015),
            ring_radii * np.sin(ring_angles),
        )
    )
    ring_colors = np.tile(np.array([[30, 115, 150]], dtype=np.float32), (ring_radii.size, 1))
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

    turn = elapsed * 0.075
    cos_turn, sin_turn = math.cos(turn), math.sin(turn)
    x = points[:, 0] * cos_turn - points[:, 2] * sin_turn
    depth = points[:, 0] * sin_turn + points[:, 2] * cos_turn
    perspective = 900.0 / np.maximum(4.4 - depth, 1.2)
    cell_x = ((W * 0.5 + x * perspective) / font.size("M")[0]).astype(int)
    cell_y = ((H * 0.69 - (points[:, 1] - depth * 0.32) * perspective) / font.get_linesize()).astype(int)
    cell_width = W // font.size("M")[0]
    cell_height = H // font.get_linesize()
    visible = (
        (cell_x >= 0)
        & (cell_x < cell_width)
        & (cell_y >= 0)
        & (cell_y < cell_height)
    )
    ids = cell_y[visible] * cell_width + cell_x[visible]
    order = np.argsort(-depth[visible], kind="stable")
    unique_cells, first = np.unique(ids[order], return_index=True)
    selected = np.flatnonzero(visible)[order[first]]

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
    screen.blits(blits, doreturn=False)
    glow = pygame.transform.smoothscale(screen, (W // 4, H // 4))
    screen.blit(
        pygame.transform.smoothscale(glow, (W, H)),
        (0, 0),
        special_flags=pygame.BLEND_ADD,
    )


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Lotus - growing ASCII art")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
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

        elapsed = (time.perf_counter() - start) % DURATION
        draw_scene(screen, font, geometry, elapsed)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
