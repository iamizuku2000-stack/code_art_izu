# Watermark ID: @iamizuku2000-stack
import math
import os
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 15
FPS = 60
DURATION = 16.0
BG = (0, 0, 0)
RAMP = " .,:;+=xo*#&%@"
ANIMATION_SPEED = 0.5
WATERMARK = "@iamizuku2000-stack"
GLYPHS = {}


def glyph(font, character, color):
    key = (id(font), character, color)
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


def make_stars():
    rng = np.random.default_rng(314159)
    arm_points = []
    for arm in range(3):
        radius = np.linspace(0.10, 1.0, 520)
        angle = arm * (2 * math.pi / 3) + 1.05 * np.log(radius + 0.12)
        angle += rng.normal(0.0, 0.004 + radius * 0.010, radius.size)
        arm_points.append(
            np.column_stack(
                (
                    radius * np.cos(angle),
                    rng.normal(0.0, 0.016 + 0.025 * radius, radius.size),
                    radius * np.sin(angle),
                )
            )
        )

    field_count = 260
    field_radius = np.sqrt(rng.random(field_count))
    field_angle = rng.uniform(0, 2 * math.pi, field_count)
    field = np.column_stack(
        (
            field_radius * np.cos(field_angle),
            rng.normal(0.0, 0.025 + 0.035 * field_radius, field_count),
            field_radius * np.sin(field_angle),
        )
    )

    core_count = 420
    core_radius = rng.random(core_count) ** 2 * 0.20
    core_angle = rng.uniform(0, 2 * math.pi, core_count)
    core = np.column_stack(
        (
            core_radius * np.cos(core_angle),
            rng.normal(0.0, 0.045, core_count),
            core_radius * np.sin(core_angle),
        )
    )
    stars = np.concatenate((*arm_points, field, core))
    warmth = rng.random(stars.shape[0])
    return stars, warmth


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Galaxy - original ASCII art")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    small_font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew", 12
    )
    cw, ch = font.size("M")
    cols, rows = W // cw, H // ch
    stars, warmth = make_stars()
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
        camera_azimuth = elapsed * (2 * math.pi / DURATION)
        camera_tilt = -1.08 + 0.10 * math.sin(elapsed * 2 * math.pi / DURATION)
        camera_distance = 3.8 + 0.16 * math.sin(elapsed * 2 * math.pi / DURATION)
        camera_lens = 1320 * (1.0 + 0.035 * math.sin(elapsed * 2 * math.pi / DURATION))

        cy, sy = math.cos(camera_azimuth), math.sin(camera_azimuth)
        ct, st = math.cos(camera_tilt), math.sin(camera_tilt)
        x = stars[:, 0] * cy - stars[:, 2] * sy
        z = stars[:, 0] * sy + stars[:, 2] * cy
        y = stars[:, 1] * ct - z * st
        z = stars[:, 1] * st + z * ct

        radius = np.sqrt(stars[:, 0] ** 2 + stars[:, 2] ** 2)
        perspective = camera_lens / np.maximum(camera_distance - z, 1.4)
        sx = ((W * 0.50 + x * perspective) / cw).astype(int)
        sy = ((H * 0.50 - y * perspective) / ch).astype(int)

        light = np.clip(
            0.30
            + 0.58 * (1.0 - radius)
            + 0.12 * np.sin(elapsed * 2.0 + radius * 12.0),
            0.24,
            1.0,
        )

        screen.fill(BG)
        blits = []
        visible = (sx >= 0) & (sx < cols) & (sy >= 0) & (sy < rows)
        ids = sy[visible] * cols + sx[visible]
        visible_indices = np.flatnonzero(visible)
        unique, selected = frontmost_cells(ids, z[visible], visible_indices, rows * cols)

        for cell, star_index, brightness in zip(unique, selected, light[selected]):
            row, col = divmod(int(cell), cols)
            char = RAMP[min(int(brightness * (len(RAMP) - 1)), len(RAMP) - 1)]
            if star_index % 7 == 0:
                char = str(star_index % 10)
            if warmth[star_index] > 0.82:
                color = (255, int(175 + 80 * brightness), 205)
            else:
                color = (
                    int(145 + 110 * brightness),
                    int(175 + 80 * brightness),
                    255,
                )
            color = tuple((channel // 8) * 8 for channel in color)
            blits.append((glyph(font, char, color), (col * cw, row * ch)))

        label = "G A L A X Y"
        start_x = cols // 2 - len(label) // 2
        for i, char in enumerate(label):
            blits.append(
                (
                    glyph(font, char, (220, 225, 255)),
                    ((start_x + i) * cw, (rows - 3) * ch),
                )
            )
        blits.append((glyph(small_font, WATERMARK, (110, 150, 195)), (26, H - 20)))

        screen.blits(blits, doreturn=False)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
