import pygame

from config import BG_COLOR, CHUNK_SIZE, FPS, SCREEN_HEIGHT, SCREEN_WIDTH, WINDOW_TITLE
from core.camera import Camera
from core.world_manager import WorldManager
from entities.player import Player
from generation.biome_generator import BiomeGenerator
from generation.noise_generator import NoiseGenerator
from generation.seed_manager import SeedManager
from persistence.save_manager import SaveManager
from rendering.ui_renderer import UIRenderer


def build_world(seed: str | None = None) -> tuple[SeedManager, WorldManager]:
    seed_manager = SeedManager(seed)
    elevation_noise = NoiseGenerator(seed_manager.derive_seed("elevation"), scale=55.0)
    temperature_noise = NoiseGenerator(
        seed_manager.derive_seed("temperature"), scale=90.0
    )
    moisture_noise = NoiseGenerator(seed_manager.derive_seed("moisture"), scale=90.0)
    biome_gen = BiomeGenerator(elevation_noise, temperature_noise, moisture_noise)
    return seed_manager, WorldManager(biome_gen)


def draw_world(
    screen: pygame.Surface,
    camera: Camera,
    world_manager: WorldManager,
) -> None:
    for chunk in world_manager.get_visible_chunks(camera.x, camera.y):
        if chunk.surface is None:
            continue
        wx1 = chunk.chunk_x * CHUNK_SIZE
        wy1 = chunk.chunk_y * CHUNK_SIZE
        sx1, sy1 = camera.world_to_screen(wx1, wy1)
        sx2, sy2 = camera.world_to_screen(wx1 + CHUNK_SIZE, wy1 + CHUNK_SIZE)
        if sx2 <= 0 or sy2 <= 0 or sx1 >= SCREEN_WIDTH or sy1 >= SCREEN_HEIGHT:
            continue

        scaled = chunk.get_scaled_surface(sx2 - sx1, sy2 - sy1)
        if scaled is not None:
            screen.blit(scaled, (sx1, sy1))


def main() -> None:
    pygame.init()
    try:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        clock = pygame.time.Clock()
        ui = UIRenderer()
        save_manager = SaveManager()
        saved = save_manager.load()

        if saved is not None:
            seed_manager, world_manager = build_world(str(saved["seed"]))
            player = Player(float(saved["player_x"]), float(saved["player_y"]))
            camera = Camera(player.x, player.y, float(saved["zoom"]))
        else:
            seed_manager, world_manager = build_world("earth-01")
            player = Player()
            camera = Camera()

        world_manager.update(camera.x, camera.y, max_new_chunks=None)

        entering_seed = False
        seed_buffer = ""

        dt = 0.0
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEWHEEL:
                    camera.adjust_zoom(event.y)
                elif event.type == pygame.KEYDOWN:
                    if entering_seed:
                        if event.key == pygame.K_ESCAPE:
                            entering_seed = False
                            seed_buffer = ""
                        elif event.key == pygame.K_RETURN:
                            if seed_buffer.strip():
                                seed_manager, world_manager = build_world(
                                    seed_buffer.strip()
                                )
                                player.x = 0.0
                                player.y = 0.0
                                camera.follow(player.x, player.y, dt)
                                world_manager.update(
                                    camera.x, camera.y, max_new_chunks=None
                                )
                            entering_seed = False
                            seed_buffer = ""
                        elif event.key == pygame.K_BACKSPACE:
                            seed_buffer = seed_buffer[:-1]
                        elif event.unicode and event.unicode.isprintable():
                            seed_buffer += event.unicode
                    else:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        elif event.key == pygame.K_r:
                            seed_manager, world_manager = build_world(None)
                            player.x = 0.0
                            player.y = 0.0
                            camera.follow(player.x, player.y, dt)
                            world_manager.update(
                                camera.x, camera.y, max_new_chunks=None
                            )
                        elif event.key == pygame.K_RETURN:
                            entering_seed = True
                            seed_buffer = ""
                        elif event.key == pygame.K_F3:
                            ui.show_debug = not ui.show_debug
                        elif event.key == pygame.K_F5:
                            save_manager.save(
                                seed_manager.raw_seed, player.x, player.y, camera.zoom
                            )
                        elif event.key == pygame.K_h:
                            ui.show_help = not ui.show_help

            if not entering_seed:
                keys = pygame.key.get_pressed()
                dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (
                    keys[pygame.K_a] or keys[pygame.K_LEFT]
                )
                dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (
                    keys[pygame.K_w] or keys[pygame.K_UP]
                )
                if dx != 0 or dy != 0:
                    player.move(dx, dy, dt)

            camera.follow(player.x, player.y, dt)
            world_manager.update(camera.x, camera.y, max_new_chunks=1)

            screen.fill(BG_COLOR)
            draw_world(screen, camera, world_manager)
            ui.draw_chunk_grid(screen, camera, world_manager)
            player.draw(screen, camera)
            ui.draw(
                screen,
                camera,
                world_manager,
                seed_manager.raw_seed,
                clock.get_fps(),
                entering_seed,
                seed_buffer,
            )
            pygame.display.flip()

            dt = clock.tick(FPS) / 1000.0

        save_manager.save(seed_manager.raw_seed, player.x, player.y, camera.zoom)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
