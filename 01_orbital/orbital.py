import math
import os
import sys
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 16
FPS = 60
DURATION = 12.0
BG = (0, 0, 0)
RAMP = " .,:;irsXA253hMHGS#9B&@"


def particles(count=14000):
    rng = np.random.default_rng(2026)
    arm = rng.integers(0, 5, count)
    radius = rng.random(count) ** 0.72
    spread = rng.normal(0.0, 0.10 + radius * 0.16, count)
    angle = arm * (2 * math.pi / 5) + radius * 5.2 + spread * 3.0
    wobble = rng.normal(0.0, 0.08, count)

    x = radius * np.cos(angle)
    y = radius * np.sin(angle)
    z = wobble + 0.22 * np.sin(radius * 14.0 + arm)
    point_size = rng.random(count)
    return np.column_stack((x, y, z)), point_size


def rotate_yz(points, yaw, tilt):
    cy, sy = math.cos(yaw), math.sin(yaw)
    ct, st = math.cos(tilt), math.sin(tilt)
    x = points[:, 0] * cy - points[:, 2] * sy
    z = points[:, 0] * sy + points[:, 2] * cy
    y = points[:, 1] * ct - z * st
    z = points[:, 1] * st + z * ct
    return np.column_stack((x, y, z))


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Orbital - original ASCII art")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    cw, ch = font.size("M")
    cols, rows = W // cw, H // ch
    points, point_size = particles()
    rng = np.random.default_rng(805)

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
        progress = elapsed / DURATION
        pulse = 0.95 + 0.08 * math.sin(elapsed * 1.7)
        rotated = rotate_yz(points * pulse, elapsed * 0.23, -0.42)

        depth = rotated[:, 2]
        perspective = 1.0 / np.maximum(2.8 - depth, 0.8)
        sx = ((rotated[:, 0] * perspective * 850 + W * 0.5) / cw).astype(int)
        sy = ((H * 0.48 - rotated[:, 1] * perspective * 850) / ch).astype(int)

        visible = (
            (sx >= 0)
            & (sx < cols)
            & (sy >= 0)
            & (sy < rows)
        )
        ids = sy[visible] * cols + sx[visible]
        order = np.argsort(-depth[visible], kind="stable")
        unique, first = np.unique(ids[order], return_index=True)
        selected = np.flatnonzero(visible)[order[first]]

        luminosity = np.clip(
            0.35 + point_size[selected] * 0.45
            + 0.20 * np.sin(depth[selected] * 5.0 - elapsed * 2.0),
            0.0,
            1.0,
        )
        char_indices = (luminosity * (len(RAMP) - 1)).astype(int)
        chars = np.array(list(RAMP))[char_indices]
        numeric = selected % 6 == 0
        chars[numeric] = np.array(list("0123456789"))[selected[numeric] % 10]

        screen.fill(BG)
        blits = []
        rr = unique // cols
        cc = unique % cols
        for row, col, char, light in zip(rr, cc, chars, luminosity):
            if char == " ":
                continue
            blue = int(180 + 75 * light)
            green = int(100 + 155 * light)
            red = int(35 + 100 * (1.0 - light))
            surface = font.render(char, True, (red, green, blue))
            blits.append((surface, (int(col * cw), int(row * ch))))

        title = "O R B I T"
        title_x = cols // 2 - len(title) // 2
        title_y = rows - 4
        for i, char in enumerate(title):
            if char != " ":
                surface = font.render(char, True, (210, 220, 255))
                blits.append((surface, (title_x * cw + i * cw, title_y * ch)))

        glow = int(55 + 35 * math.sin(elapsed * 2.4))
        core = font.render("+" if glow > 70 else "*", True, (glow + 90, glow + 140, 255))
        blits.append((core, (W // 2 - cw // 2, H // 2 - ch // 2)))
        screen.blits(blits, doreturn=False)

        small = pygame.transform.smoothscale(screen, (W // 4, H // 4))
        screen.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0),
                    special_flags=pygame.BLEND_ADD)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
