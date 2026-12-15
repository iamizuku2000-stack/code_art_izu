import math
import os
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 15
FPS = 60
DURATION = 14.0
BG = (0, 0, 0)
RAMP = " .:-=+*#%@"


def bell_points(count=10000):
    rng = np.random.default_rng(42)
    u = rng.random(count)
    v = rng.random(count)
    angle = u * 2 * math.pi
    radius = np.sqrt(v)
    return np.column_stack(
        (
            radius * np.cos(angle),
            0.55 - 0.58 * radius ** 1.7 + 0.035 * rng.normal(size=count),
            radius * np.sin(angle),
        )
    )


def tentacle_points(strand_count=32, points_per_strand=180):
    rng = np.random.default_rng(73)
    strands = np.repeat(np.arange(strand_count), points_per_strand)
    progress = np.tile(np.linspace(0.0, 1.0, points_per_strand), strand_count)
    base_angle = strands * (2 * math.pi / strand_count)
    base_angle = base_angle + rng.normal(0.0, 0.025, len(strands))
    strand_radius = rng.uniform(0.10, 0.43, strand_count)
    base_radius = np.repeat(strand_radius, points_per_strand)
    base_radius = base_radius + rng.normal(0.0, 0.008, len(strands))
    return strands, progress, base_angle, base_radius


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Jellyfish - original ASCII art")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    cw, ch = font.size("M")
    cols, rows = W // cw, H // ch
    bell = bell_points()
    tentacles = tentacle_points()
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
        drift = 0.09 * math.sin(elapsed * 0.55)
        pulse = 0.92 + 0.10 * math.sin(elapsed * 1.35)

        bell_x = bell[:, 0] * pulse + drift
        bell_y = bell[:, 1] - 0.06 * math.sin(elapsed * 1.35)
        bell_z = bell[:, 2] * pulse
        depth = bell_z
        scale = 760 / np.maximum(3.2 - depth, 1.5)
        sx = ((W * 0.50 + bell_x * scale) / cw).astype(int)
        sy = ((H * 0.50 - bell_y * scale) / ch).astype(int)

        strands, progress, base_angle, base_radius = tentacles
        current = 0.10 * np.sin(elapsed * 1.8 + progress * 5.0 + base_angle)
        tx = drift + (base_radius + 0.03 * progress) * np.cos(base_angle) + current
        ty = 0.10 - progress * (1.10 + 0.12 * np.sin(base_angle * 2))
        tz = (base_radius + 0.02 * progress) * np.sin(base_angle)
        tentacle_scale = 760 / np.maximum(3.2 - tz, 1.5)
        tsx = ((W * 0.50 + tx * tentacle_scale) / cw).astype(int)
        tsy = ((H * 0.50 - ty * tentacle_scale) / ch).astype(int)

        screen.fill(BG)
        blits = []
        visible = (sx >= 0) & (sx < cols) & (sy >= 0) & (sy < rows)
        ids = sy[visible] * cols + sx[visible]
        order = np.argsort(-depth[visible], kind="stable")
        unique, first = np.unique(ids[order], return_index=True)
        selected = np.flatnonzero(visible)[order[first]]
        for cell, particle in zip(unique, selected):
            row, col = divmod(int(cell), cols)
            light = np.clip(0.68 + depth[particle] * 0.42, 0.35, 1.0)
            char = RAMP[int(light * (len(RAMP) - 1))]
            if particle % 7 == 0:
                char = str(particle % 10)
            blue = int(205 + 50 * light)
            red = int(95 + 155 * light)
            blits.append(
                (
                    font.render(char, True, (red, 160, blue)),
                    (col * cw, row * ch),
                )
            )

        tentacle_visible = (tsx >= 0) & (tsx < cols) & (tsy >= 0) & (tsy < rows)
        tentacle_ids = tsy[tentacle_visible] * cols + tsx[tentacle_visible]
        tentacle_cells, tentacle_first = np.unique(tentacle_ids, return_index=True)
        tentacle_selected = np.flatnonzero(tentacle_visible)[tentacle_first]
        for cell, point in zip(tentacle_cells, tentacle_selected):
            row, col = divmod(int(cell), cols)
            progress_value = progress[point]
            x, y = col, row
            char = ":" if progress_value < 0.55 else "."
            color = (115, int(190 + 65 * progress_value), 255)
            blits.append((font.render(char, True, color), (x * cw, y * ch)))

        label = "J E L L Y F I S H"
        label_x = cols // 2 - len(label) // 2
        for i, char in enumerate(label):
            blits.append(
                (
                    font.render(char, True, (210, 225, 255)),
                    ((label_x + i) * cw, (rows - 3) * ch),
                )
            )

        screen.blits(blits, doreturn=False)
        small = pygame.transform.smoothscale(screen, (W // 4, H // 4))
        screen.blit(
            pygame.transform.smoothscale(small, (W, H)),
            (0, 0),
            special_flags=pygame.BLEND_ADD,
        )
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
