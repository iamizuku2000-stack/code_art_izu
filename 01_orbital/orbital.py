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
BG = (0, 0, 0)
RAMP = " .,:;irsXA253hMHGS#9B&@"
DIGITS = "0123456789"
ANIMATION_SPEED = 0.5
CAMERA_ORBIT_SECONDS = 36.0
CAMERA_PLANET_TOUR_START = 5.5
CAMERA_PLANET_TOUR_END = 28.0
WATERMARK = "@iamizuku2000-stack"
GLYPHS = {}
PLANETS = (
    ("MERCURY", 132, 0.45, 0.9, (175, 173, 165), 2.2),
    ("VENUS", 186, 2.20, 0.65, (245, 183, 105), 3.2),
    ("EARTH", 244, 4.25, 0.48, (75, 156, 255), 3.8),
    ("MARS", 300, 1.35, 0.36, (255, 104, 78), 3.2),
    ("JUPITER", 358, 3.55, 0.22, (238, 186, 128), 5.8),
    ("SATURN", 416, 5.35, 0.16, (242, 219, 158), 5.0),
)
CAMERA_TRACK_FRACTION = 0.25


def glyph(font, character, color):
    key = (id(font), character, color)
    if key not in GLYPHS:
        GLYPHS[key] = font.render(character, True, color)
    return GLYPHS[key]


def make_stars(count=260):
    rng = np.random.default_rng(2026)
    return (
        rng.integers(0, W, count),
        rng.integers(35, H - 55, count),
        rng.uniform(0.35, 1.0, count),
        rng.uniform(0, 2 * math.pi, count),
        rng.uniform(1.0, 3.8, count),
    )


def smoothstep(start, end, value):
    amount = np.clip((value - start) / (end - start), 0.0, 1.0)
    return amount * amount * (3.0 - 2.0 * amount)


def planet_position(planet, elapsed):
    _, orbit, phase, speed, _, _ = planet
    angle = phase + elapsed * speed
    return orbit * math.cos(angle), orbit * math.sin(angle)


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
    star_x, star_y, star_brightness, star_phase, star_frequency = make_stars()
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

        elapsed = (time.perf_counter() - start) * ANIMATION_SPEED
        camera_time = min(elapsed, CAMERA_ORBIT_SECONDS)
        screen.fill(BG)
        star_pulse = (np.sin(elapsed * star_frequency + star_phase) + 1.0) * 0.5
        for x, y, brightness, pulse in zip(star_x, star_y, star_brightness, star_pulse):
            twinkle = 0.18 + 0.82 * pulse
            color = (
                int((55 + 90 * brightness) * twinkle),
                int((80 + 130 * brightness) * twinkle),
                int((125 + 130 * brightness) * twinkle),
            )
            screen.set_at((int(x), int(y)), color)

        center = (W // 2, int(H * 0.53))
        camera_azimuth = elapsed * (4 * math.pi / CAMERA_ORBIT_SECONDS)
        camera_elevation = 0.18 + 0.68 * math.sin(camera_azimuth)

        if camera_time < 4.0:
            target_x, target_z = 0.0, 0.0
            zoom = 4.2 - 3.2 * smoothstep(0.0, 4.0, camera_time)
            focus_label = "SUN / PULLBACK"
        elif camera_time < CAMERA_PLANET_TOUR_START:
            mercury_x, mercury_z = planet_position(PLANETS[0], elapsed)
            move_in = smoothstep(4.0, CAMERA_PLANET_TOUR_START, camera_time)
            target_x = mercury_x * move_in * CAMERA_TRACK_FRACTION
            target_z = mercury_z * move_in * CAMERA_TRACK_FRACTION
            zoom = 1.0 + 0.65 * move_in
            focus_label = "MERCURY / APPROACH"
        elif camera_time < CAMERA_PLANET_TOUR_END:
            tour_progress = (camera_time - CAMERA_PLANET_TOUR_START) / (
                CAMERA_PLANET_TOUR_END - CAMERA_PLANET_TOUR_START
            )
            planet_slot = min(int(tour_progress * len(PLANETS)), len(PLANETS) - 1)
            slot_progress = tour_progress * len(PLANETS) - planet_slot
            current_planet = PLANETS[planet_slot]
            planet_x, planet_z = planet_position(current_planet, elapsed)
            if slot_progress > 0.78 and planet_slot < len(PLANETS) - 1:
                next_x, next_z = planet_position(PLANETS[planet_slot + 1], elapsed)
                transfer = smoothstep(0.78, 1.0, slot_progress)
                planet_x += (next_x - planet_x) * transfer
                planet_z += (next_z - planet_z) * transfer
            target_x = planet_x * CAMERA_TRACK_FRACTION
            target_z = planet_z * CAMERA_TRACK_FRACTION
            zoom = 1.65
            focus_label = f"{planet_slot + 1:02d} {current_planet[0]} / FLYBY"
        else:
            last_x, last_z = planet_position(PLANETS[-1], elapsed)
            return_to_wide = smoothstep(CAMERA_PLANET_TOUR_END, 35.0, camera_time)
            target_x = last_x * CAMERA_TRACK_FRACTION * (1.0 - return_to_wide)
            target_z = last_z * CAMERA_TRACK_FRACTION * (1.0 - return_to_wide)
            zoom = 1.65 - 0.72 * smoothstep(CAMERA_PLANET_TOUR_END, 35.0, camera_time)
            focus_label = "SOLAR SYSTEM / WIDE"

        camera_distance = 1720 + 65 * math.sin(elapsed * 2 * math.pi / CAMERA_ORBIT_SECONDS)
        camera_lens = 1450 * zoom
        camera_cos = math.cos(camera_azimuth)
        camera_sin = math.sin(camera_azimuth)

        def project(world_x, world_z):
            relative_x = world_x - target_x
            relative_z = world_z - target_z
            camera_x = relative_x * camera_cos - relative_z * camera_sin
            camera_depth = relative_x * camera_sin + relative_z * camera_cos
            depth = camera_depth * math.cos(camera_elevation)
            scale = camera_lens / (camera_distance - depth)
            px = center[0] + camera_x * scale
            py = center[1] - camera_depth * math.sin(camera_elevation) * scale
            return int(px), int(py)

        if zoom < 1.65:
            for _, orbit, _, _, _, _ in PLANETS:
                orbit_points = [
                    project(orbit * math.cos(angle), orbit * math.sin(angle))
                    for angle in np.linspace(0, 2 * math.pi, 160)
                ]
                pygame.draw.lines(screen, (23, 38, 58), True, orbit_points, 1)

        # A warm ASCII corona keeps the Sun luminous even at wide camera distances.
        sun_x, sun_y = project(0.0, 0.0)
        sun_col, sun_row = sun_x // cw, sun_y // ch
        sun_radius = 4.8 * zoom
        sun_radius_y = sun_radius * cw / ch
        glow_radius = min(42.0, max(12.0, sun_radius * 2.7))
        glow_radius_y = glow_radius * cw / ch
        for dy in range(-int(math.ceil(glow_radius_y)), int(math.ceil(glow_radius_y)) + 1):
            for dx in range(-int(math.ceil(glow_radius)), int(math.ceil(glow_radius)) + 1):
                nx, ny = dx / glow_radius, dy / glow_radius_y
                distance_squared = nx * nx + ny * ny
                if distance_squared >= 1.0:
                    continue
                sun_nx, sun_ny = dx / sun_radius, dy / sun_radius_y
                if sun_nx * sun_nx + sun_ny * sun_ny <= 1.0:
                    continue
                intensity = (1.0 - distance_squared) ** 2
                color = (
                    int(170 * intensity),
                    int(68 * intensity),
                    int(12 * intensity),
                )
                char = "." if intensity < 0.35 else ":"
                screen.blit(
                    glyph(font, char, color),
                    ((sun_col + dx) * cw, (sun_row + dy) * ch),
                )

        sun_extent_x = int(math.ceil(sun_radius))
        sun_extent_y = int(math.ceil(sun_radius_y))
        for dy in range(-sun_extent_y, sun_extent_y + 1):
            for dx in range(-sun_extent_x, sun_extent_x + 1):
                nx, ny = dx / sun_radius, dy / sun_radius_y
                r2 = nx * nx + ny * ny
                if r2 > 1:
                    continue
                normal_z = math.sqrt(1 - r2)
                diffuse = max(0.0, (0.25 * nx - 0.35 * ny + 0.9 * normal_z))
                light = 0.36 + 0.64 * diffuse
                char = RAMP[min(int(light * (len(RAMP) - 1)), len(RAMP) - 1)]
                color = tuple(
                    (channel // 8) * 8
                    for channel in (255, int(95 + 145 * light), int(28 + 80 * light))
                )
                screen.blit(glyph(font, char, color), ((sun_col + dx) * cw, (sun_row + dy) * ch))

        for index, (name, orbit, phase, speed, color, radius) in enumerate(PLANETS):
            planet_x, planet_z = planet_position(PLANETS[index], elapsed)
            px, py = project(planet_x, planet_z)
            col, row = int(px / cw), int(py / ch)
            radius *= zoom
            if radius > 11:
                radius = 11
            radius_y = radius * cw / ch
            for dy in range(-int(math.ceil(radius_y)) - 1, int(math.ceil(radius_y)) + 2):
                for dx in range(-int(radius) - 1, int(radius) + 2):
                    nx, ny = dx / radius, dy / radius_y
                    r2 = nx * nx + ny * ny
                    if r2 > 1:
                        continue
                    nz = math.sqrt(1 - r2)
                    diffuse = max(0.0, -0.45 * nx - 0.25 * ny + 0.86 * nz)
                    light = 0.18 + 0.82 * diffuse
                    ramp_index = min(int(light * (len(RAMP) - 1)), len(RAMP) - 1)
                    char = RAMP[ramp_index]
                    numbered = (dx * 3 + dy * 5 + index) % 3 == 0
                    if numbered:
                        char = DIGITS[(abs(dx * 7 + dy * 3 + index * 11)) % len(DIGITS)]
                        tint = tuple(
                            min(255, int(channel * 0.55 + 110)) // 8 * 8
                            for channel in color
                        )
                    else:
                        tint = tuple(
                            (int(channel * (0.35 + 0.65 * light)) // 8) * 8
                            for channel in color
                        )
                    screen.blit(glyph(font, char, tint), ((col + dx) * cw, (row + dy) * ch))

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
        screen.blit(glyph(small_font, title, (135, 174, 218)), (26, 22))
        screen.blit(glyph(small_font, f"CAMERA TOUR   /   {focus_label}", (94, 160, 205)), (26, H - 36))
        screen.blit(glyph(small_font, WATERMARK, (110, 150, 195)), (26, H - 20))
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
