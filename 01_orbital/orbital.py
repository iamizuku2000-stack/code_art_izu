import math
import os
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import numpy as np
import pygame


W, H = 960, 760
FONT_SIZE = 16
FPS = 60
BG = (0, 0, 0)
RAMP = " .,:;irsXA253hMHGS#9B&@"
CAMERA_ORBIT_SECONDS = 36.0
PLANETS = (
    ("MERCURY", 132, 0.45, 0.9, (175, 173, 165), 1.3),
    ("VENUS", 186, 2.20, 0.65, (245, 183, 105), 2.0),
    ("EARTH", 244, 4.25, 0.48, (75, 156, 255), 2.2),
    ("MARS", 300, 1.35, 0.36, (255, 104, 78), 1.8),
    ("JUPITER", 358, 3.55, 0.22, (238, 186, 128), 3.6),
    ("SATURN", 416, 5.35, 0.16, (242, 219, 158), 3.0),
)


def make_stars(count=260):
    rng = np.random.default_rng(2026)
    return (
        rng.integers(0, W, count),
        rng.integers(35, H - 55, count),
        rng.uniform(0.35, 1.0, count),
    )


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Orbit - ASCII solar system")
    font = pygame.font.SysFont(
        "consolas,menlo,dejavusansmono,liberationmono,couriernew",
        FONT_SIZE,
        bold=True,
    )
    small_font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", 12)
    cw, ch = font.size("M")
    cols, rows = W // cw, H // ch
    star_x, star_y, star_brightness = make_stars()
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

        elapsed = time.perf_counter() - start
        screen.fill(BG)
        for x, y, brightness in zip(star_x, star_y, star_brightness):
            color = (int(60 + 90 * brightness), int(95 + 120 * brightness), int(145 + 110 * brightness))
            screen.set_at((int(x), int(y)), color)

        center = (W // 2, int(H * 0.53))
        camera_azimuth = elapsed * (2 * math.pi / CAMERA_ORBIT_SECONDS)
        camera_elevation = 0.38 + 0.08 * math.sin(elapsed * 0.19)
        camera_distance = 1680 + 65 * math.sin(elapsed * 0.15)
        camera_lens = 1450
        camera_cos = math.cos(camera_azimuth)
        camera_sin = math.sin(camera_azimuth)

        def project(world_x, world_z):
            camera_x = world_x * camera_cos - world_z * camera_sin
            camera_depth = world_x * camera_sin + world_z * camera_cos
            depth = camera_depth * math.cos(camera_elevation)
            scale = camera_lens / (camera_distance - depth)
            px = center[0] + camera_x * scale
            py = center[1] - camera_depth * math.sin(camera_elevation) * scale
            return int(px), int(py)

        for name, orbit, phase, speed, color, radius in PLANETS:
            orbit_points = [
                project(orbit * math.cos(angle), orbit * math.sin(angle))
                for angle in np.linspace(0, 2 * math.pi, 160)
            ]
            pygame.draw.lines(screen, (23, 38, 58), True, orbit_points, 1)

        # A luminous, cell-shaded sun anchors the orbital paths.
        sun_col, sun_row = center[0] // cw, center[1] // ch
        sun_radius = 4.8
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                nx, ny = dx / sun_radius, dy / sun_radius
                r2 = nx * nx + ny * ny
                if r2 > 1:
                    continue
                normal_z = math.sqrt(1 - r2)
                diffuse = max(0.0, (0.25 * nx - 0.35 * ny + 0.9 * normal_z))
                light = 0.36 + 0.64 * diffuse
                char = RAMP[min(int(light * (len(RAMP) - 1)), len(RAMP) - 1)]
                color = (255, int(95 + 145 * light), int(28 + 80 * light))
                screen.blit(font.render(char, True, color), ((sun_col + dx) * cw, (sun_row + dy) * ch))

        for index, (name, orbit, phase, speed, color, radius) in enumerate(PLANETS):
            angle = phase + elapsed * speed
            px, py = project(orbit * math.cos(angle), orbit * math.sin(angle))
            col, row = int(px / cw), int(py / ch)
            for dy in range(-int(radius) - 1, int(radius) + 2):
                for dx in range(-int(radius) - 1, int(radius) + 2):
                    nx, ny = dx / radius, dy / radius
                    r2 = nx * nx + ny * ny
                    if r2 > 1:
                        continue
                    nz = math.sqrt(1 - r2)
                    diffuse = max(0.0, -0.45 * nx - 0.25 * ny + 0.86 * nz)
                    light = 0.18 + 0.82 * diffuse
                    ramp_index = min(int(light * (len(RAMP) - 1)), len(RAMP) - 1)
                    char = RAMP[ramp_index]
                    if dx == 0 and dy == 0 and index in (2, 4):
                        char = "3" if index == 2 else "5"
                    tint = tuple(int(channel * (0.35 + 0.65 * light)) for channel in color)
                    screen.blit(font.render(char, True, tint), ((col + dx) * cw, (row + dy) * ch))

            if name == "SATURN":
                ring_rect = pygame.Rect(
                    int(px - cw * 5), int(py - ch * 2), cw * 10, ch * 4
                )
                pygame.draw.ellipse(screen, (205, 179, 120), ring_rect, 1)
                pygame.draw.line(
                    screen,
                    (240, 218, 164),
                    (int(px - cw * 5), int(py)),
                    (int(px + cw * 5), int(py)),
                    1,
                )

        title = "SOLAR SYSTEM  /  01"
        screen.blit(small_font.render(title, True, (135, 174, 218)), (26, 22))
        screen.blit(small_font.render("ORBITAL MECHANICS   •   6 WORLDS", True, (94, 122, 155)), (26, H - 36))
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
