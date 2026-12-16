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
DURATION = 24.0
BG = (0, 0, 0)
RAMP = " .:-=+*#%@"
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


def first_cells(cell_ids, point_indices, cell_count):
    sentinel = np.iinfo(np.int32).max
    first_by_cell = np.full(cell_count, sentinel, dtype=np.int32)
    np.minimum.at(first_by_cell, cell_ids, point_indices)
    cells = np.flatnonzero(first_by_cell != sentinel)
    return cells, first_by_cell[cells]


def bell_points(count=10000):
    rng = np.random.default_rng(42)
    radius = np.sqrt(rng.random(count))
    angle = rng.random(count) * 2 * math.pi
    ridge = 0.035 * np.cos(angle * 12) * radius**5
    dome = np.sqrt(np.maximum(0.0, 1.0 - radius**2))
    x = radius * np.cos(angle)
    z = radius * np.sin(angle)
    y = 0.78 * dome + ridge
    return np.column_stack((x, y, z)), radius, angle


def tentacle_points(strand_count=28, points_per_strand=130):
    rng = np.random.default_rng(73)
    strand = np.repeat(np.arange(strand_count), points_per_strand)
    progress = np.tile(np.linspace(0.0, 1.0, points_per_strand), strand_count)
    angles = np.linspace(0.0, 2 * math.pi, strand_count, endpoint=False)
    angle = np.repeat(angles, points_per_strand)
    start_radius = rng.uniform(0.24, 0.82, strand_count)
    radius = np.repeat(start_radius, points_per_strand)
    lengths = rng.uniform(0.72, 1.24, strand_count)
    length = np.repeat(lengths, points_per_strand)
    phase = np.repeat(rng.uniform(0, 2 * math.pi, strand_count), points_per_strand)
    return strand, progress, angle, radius, length, phase


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Jellyfish - ASCII ocean life")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    small_font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", 12)
    cw, ch = font.size("M")
    cols, rows = W // cw, H // ch
    bell, bell_radius, bell_angle = bell_points()
    tentacles = tentacle_points()
    clock = pygame.time.Clock()
    start = time.perf_counter()
    rng = np.random.default_rng(211)
    drifting = np.column_stack(
        (rng.uniform(20, W - 20, 130), rng.uniform(80, H - 80, 130), rng.uniform(0.2, 1.0, 130))
    )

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
        pulse_phase = elapsed * 1.35
        pulse = 0.82 + 0.18 * (0.5 + 0.5 * math.sin(pulse_phase))
        drift = 0.12 * math.sin(elapsed * 0.22)
        swim_y = 0.10 * math.sin(elapsed * 0.45)
        camera_yaw = elapsed * (2 * math.pi / DURATION)
        camera_pitch = -0.18 + 0.10 * math.sin(elapsed * 2 * math.pi / DURATION)
        camera_distance = 4.0 + 0.13 * math.sin(elapsed * 2 * math.pi / DURATION)
        yaw_cos, yaw_sin = math.cos(camera_yaw), math.sin(camera_yaw)
        pitch_cos, pitch_sin = math.cos(camera_pitch), math.sin(camera_pitch)

        bell_x = bell[:, 0] * pulse + drift
        bell_y = bell[:, 1] * (0.88 + 0.12 * pulse) + swim_y
        bell_z = bell[:, 2] * pulse
        bell_camera_x = bell_x * yaw_cos - bell_z * yaw_sin
        bell_depth = bell_x * yaw_sin + bell_z * yaw_cos
        bell_camera_y = bell_y * pitch_cos - bell_depth * pitch_sin
        bell_depth = bell_y * pitch_sin + bell_depth * pitch_cos
        bell_scale = 1050 / np.maximum(camera_distance - bell_depth, 1.0)
        sx = ((W * 0.5 + bell_camera_x * bell_scale) / cw).astype(int)
        sy = ((H * 0.43 - bell_camera_y * bell_scale) / ch).astype(int)

        _, progress, angle, radius, length, phase = tentacles
        wave = 0.12 * np.sin(progress * 5.2 - elapsed * 1.7 + phase)
        wave += 0.035 * np.sin(progress * 11.0 + elapsed + phase * 1.7)
        tx = drift + (radius + wave * progress) * np.cos(angle)
        tz = (radius + wave * progress) * np.sin(angle)
        ty = -0.02 - progress * length + 0.05 * np.sin(elapsed * 0.7 + phase)
        tentacle_camera_x = tx * yaw_cos - tz * yaw_sin
        tentacle_depth = tx * yaw_sin + tz * yaw_cos
        tentacle_camera_y = ty * pitch_cos - tentacle_depth * pitch_sin
        tentacle_depth = ty * pitch_sin + tentacle_depth * pitch_cos
        tentacle_scale = 1050 / np.maximum(camera_distance - tentacle_depth, 1.0)
        tsx = ((W * 0.5 + tentacle_camera_x * tentacle_scale) / cw).astype(int)
        tsy = ((H * 0.43 - tentacle_camera_y * tentacle_scale) / ch).astype(int)

        screen.fill(BG)
        blits = []
        for x, y, brightness in drifting:
            twinkle = 0.55 + 0.45 * math.sin(elapsed * 1.5 + x * 0.02)
            sx_star = int(x + 7 * math.sin(elapsed * 0.16 + y))
            sy_star = int(y + 5 * math.cos(elapsed * 0.2 + x))
            if 0 <= sx_star < W and 0 <= sy_star < H:
                screen.set_at((sx_star, sy_star), (int(35 * brightness), int(80 * twinkle), int(120 * twinkle)))

        visible = (sx >= 0) & (sx < cols) & (sy >= 0) & (sy < rows)
        visible_indices = np.flatnonzero(visible)
        ids = sy[visible] * cols + sx[visible]
        cells, selected = frontmost_cells(
            ids, bell_depth[visible], visible_indices, rows * cols
        )
        for cell, particle in zip(cells, selected):
            row, col = divmod(int(cell), cols)
            normal_z = math.sqrt(max(0.0, 1.0 - bell_radius[particle] ** 2))
            light = np.clip(0.34 + 0.50 * normal_z + 0.14 * math.cos(bell_angle[particle] - elapsed * 0.3), 0.2, 1.0)
            char = RAMP[int(light * (len(RAMP) - 1))]
            if particle % 13 == 0:
                char = str(particle % 10)
            color = tuple(
                (channel // 8) * 8
                for channel in (int(100 + 155 * light), int(105 + 115 * light), 255)
            )
            blits.append((glyph(font, char, color), (col * cw, row * ch)))

        tentacle_visible = (tsx >= 0) & (tsx < cols) & (tsy >= 0) & (tsy < rows)
        tentacle_cells = tsy[tentacle_visible] * cols + tsx[tentacle_visible]
        unique_tentacles, tentacle_points_visible = first_cells(
            tentacle_cells, np.flatnonzero(tentacle_visible), rows * cols
        )
        for cell, point in zip(unique_tentacles, tentacle_points_visible):
            row, col = divmod(int(cell), cols)
            progress_value = progress[point]
            color = (35, int(145 + 100 * progress_value), 255)
            char = "1" if point % 11 == 0 else (":" if progress_value < 0.45 else ".")
            color = tuple((channel // 8) * 8 for channel in color)
            blits.append((glyph(font, char, color), (col * cw, row * ch)))

        label = "PELAGIC  /  004"
        screen.blit(glyph(small_font, label, (110, 150, 195)), (26, 22))
        screen.blits(blits, doreturn=False)
        screen.blit(glyph(small_font, WATERMARK, (110, 150, 195)), (26, H - 20))
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
