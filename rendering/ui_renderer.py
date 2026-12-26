import math
import pygame

from config import CHUNK_SIZE, SCREEN_HEIGHT
from core.camera import Camera
from core.world_manager import WorldManager


class UIRenderer:
    def __init__(self) -> None:
        self.font = pygame.font.SysFont("consolas", 16)
        self.show_debug: bool = True
        self.show_help: bool = True

    def draw(
        self,
        screen: pygame.Surface,
        camera: Camera,
        world_manager: WorldManager,
        seed: str,
        fps: float,
        entering_seed: bool,
        seed_buffer: str,
    ) -> None:
        tile_x = math.floor(camera.x)
        tile_y = math.floor(camera.y)
        elev, temp, moist, biome = world_manager.get_tile_info(tile_x, tile_y)

        primary = (
            f"Seed: {seed} | Pos: ({tile_x}, {tile_y}) | "
            f"Biome: {biome} | Zoom: {camera.zoom:.2f}x | FPS: {fps:.0f}"
        )
        self._blit_line(screen, primary, 10, 10)

        if self.show_debug:
            debug = (
                f"Elev: {elev:.2f} | Temp: {temp:.2f} | Moist: {moist:.2f} | "
                f"Chunks: {len(world_manager.chunks)} | "
                f"Chunk: {world_manager.world_to_chunk(tile_x, tile_y)}"
            )
            self._blit_line(screen, debug, 10, 34)

        if entering_seed:
            prompt = f"Enter seed (Enter=Apply, Esc=Cancel): {seed_buffer}_"
            self._blit_line(screen, prompt, 10, 62, bg=(40, 55, 85))

        if self.show_help:
            controls = (
                "WASD/Arrows: Move | Wheel: Zoom | R: Random Seed | "
                "Enter: Set Seed | F3: Debug | F5: Save | H: Help | ESC: Quit"
            )
            self._blit_line(screen, controls, 10, SCREEN_HEIGHT - 28)

    def draw_chunk_grid(
        self, screen: pygame.Surface, camera: Camera, world_manager: WorldManager
    ) -> None:
        if not self.show_debug:
            return
        for chunk in world_manager.get_visible_chunks(camera.x, camera.y):
            wx1 = chunk.chunk_x * CHUNK_SIZE
            wy1 = chunk.chunk_y * CHUNK_SIZE
            sx1, sy1 = camera.world_to_screen(wx1, wy1)
            sx2, sy2 = camera.world_to_screen(wx1 + CHUNK_SIZE, wy1 + CHUNK_SIZE)
            pygame.draw.rect(
                screen, (255, 255, 255), (sx1, sy1, sx2 - sx1, sy2 - sy1), 1
            )

    def _blit_line(
        self,
        screen: pygame.Surface,
        text: str,
        x: int,
        y: int,
        bg: tuple[int, int, int] = (15, 18, 24),
    ) -> None:
        label = self.font.render(text, True, (255, 255, 255), bg)
        screen.blit(label, (x, y))
