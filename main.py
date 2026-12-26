"""Entry point for the Infinite World Generator."""
import math
import pygame

from config import BG_COLOR, FPS, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_SIZE, WINDOW_TITLE
from core.camera import Camera
from generation.biome_generator import BIOME_COLORS, BiomeGenerator
from generation.noise_generator import NoiseGenerator
from generation.seed_manager import SeedManager

def draw_biome_preview(
    screen: pygame.Surface,
    camera: Camera,
    biome_gen: BiomeGenerator,
) -> None:
    """Draw a fixed -25..25 tile region colored by biome."""
    for wy in range(-25, 26):
        for wx in range(-25, 26):
            _, _, _, biome = biome_gen.get_environment(wx, wy)
            color = BIOME_COLORS[biome]
            sx, sy = camera.world_to_screen(wx, wy)
            pygame.draw.rect(screen, color, (sx, sy, TILE_SIZE, TILE_SIZE))

def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    camera: Camera,
    biome_gen: BiomeGenerator,
) -> None:
    """Draw a center crosshair and the inspected tile's environmental values."""
    cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
    pygame.draw.line(screen, (255, 255, 255), (cx - 6, cy), (cx + 6, cy), 1)
    pygame.draw.line(screen, (255, 255, 255), (cx, cy - 6), (cx, cy + 6), 1)

    tile_x = math.floor(camera.x)
    tile_y = math.floor(camera.y)
    elev, temp, moist, biome = biome_gen.get_environment(tile_x, tile_y)

    text = (
        f"Pos: ({tile_x}, {tile_y}) | Biome: {biome} | "
        f"Elev: {elev:.2f} | Temp: {temp:.2f} | Moist: {moist:.2f}"
    )
    label = font.render(text, True, (255, 255, 255), (15, 18, 24))
    screen.blit(label, (10, 10))

def main() -> None:
    """Initialize Pygame, run the main loop, and exit cleanly."""
    pygame.init()
    try:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("consolas", 16)
        camera = Camera()

        dt = 0.0
        running = True
        seed_manager = SeedManager("earth-01")
        elevation_noise = NoiseGenerator(seed_manager.derive_seed("elevation"), scale=35.0)
        temperature_noise = NoiseGenerator(seed_manager.derive_seed("temperature"), scale=70.0)
        moisture_noise = NoiseGenerator(seed_manager.derive_seed("moisture"), scale=70.0)
        biome_gen = BiomeGenerator(elevation_noise, temperature_noise, moisture_noise)
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (
                keys[pygame.K_a] or keys[pygame.K_LEFT]
            )
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (
                keys[pygame.K_w] or keys[pygame.K_UP]
            )
            if dx != 0 or dy != 0:
                camera.move(dx, dy, dt)

            screen.fill(BG_COLOR)
            draw_biome_preview(screen, camera, biome_gen)
            draw_hud(screen, font, camera, biome_gen)
            pygame.display.flip()

            dt = clock.tick(FPS) / 1000.0
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
