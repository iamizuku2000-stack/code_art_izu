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


def make_stars(count=2600):
    rng = np.random.default_rng(314159)
    arm = rng.integers(0, 3, count)
    radius = rng.uniform(0.08, 1.0, count)
    in_arm = rng.random(count) < 0.90
    angle = arm * (2 * math.pi / 3) + radius * 6.2
    angle += rng.normal(0.0, 0.005 + 0.012 * radius, count)
    angle = np.where(in_arm, angle, rng.uniform(0, 2 * math.pi, count))
    bulge = rng.random(count) < 0.12
    radius = np.where(bulge, rng.random(count) ** 2 * 0.22, radius)
    height = rng.normal(0.0, 0.018 + 0.055 * radius, count)
    warmth = rng.random(count)
    return np.column_stack(
        (
            radius * np.cos(angle),
            height,
            radius * np.sin(angle),
        )
    ), warmth


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Galaxy - original ASCII art")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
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

        elapsed = (time.perf_counter() - start) % DURATION
        yaw = elapsed * 0.055
        tilt = -1.16 + 0.018 * math.sin(elapsed * 0.18)

        cy, sy = math.cos(yaw), math.sin(yaw)
        ct, st = math.cos(tilt), math.sin(tilt)
        x = stars[:, 0] * cy - stars[:, 2] * sy
        z = stars[:, 0] * sy + stars[:, 2] * cy
        y = stars[:, 1] * ct - z * st
        z = stars[:, 1] * st + z * ct

        radius = np.sqrt(stars[:, 0] ** 2 + stars[:, 2] ** 2)
        perspective = 1.0 / np.maximum(3.8 - z, 1.4)
        sx = ((W * 0.50 + x * perspective * 1050) / cw).astype(int)
        sy = ((H * 0.50 - y * perspective * 1050) / ch).astype(int)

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
        order = np.argsort(-z[visible], kind="stable")
        unique, first = np.unique(ids[order], return_index=True)
        selected = np.flatnonzero(visible)[order[first]]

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
            blits.append((font.render(char, True, color), (col * cw, row * ch)))

        label = "G A L A X Y"
        start_x = cols // 2 - len(label) // 2
        for i, char in enumerate(label):
            blits.append(
                (
                    font.render(char, True, (220, 225, 255)),
                    ((start_x + i) * cw, (rows - 3) * ch),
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
