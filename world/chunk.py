import numpy as np
import pygame

from config import CHUNK_SIZE, TILE_SIZE
from generation.biome_generator import BIOME_COLORS, BiomeGenerator, classify_biome

_GRID_OVERLAY: pygame.Surface | None = None


def _get_grid_overlay() -> pygame.Surface:
    global _GRID_OVERLAY
    if _GRID_OVERLAY is None:
        pixel_size = CHUNK_SIZE * TILE_SIZE
        overlay = pygame.Surface((pixel_size, pixel_size), pygame.SRCALPHA)
        for i in range(1, CHUNK_SIZE + 1):
            pos = i * TILE_SIZE - 1
            pygame.draw.line(overlay, (0, 0, 0, 26), (0, pos), (pixel_size - 1, pos))
            pygame.draw.line(overlay, (0, 0, 0, 26), (pos, 0), (pos, pixel_size - 1))
        _GRID_OVERLAY = overlay
    return _GRID_OVERLAY


def _shade_tile(
    base_color: tuple[int, int, int],
    elev: float,
    wx: int,
    wy: int,
) -> tuple[int, int, int]:
    tile_hash = ((wx * 73856093) ^ (wy * 19349663)) & 0xFF
    jitter = (tile_hash % 13) - 6
    elev_shift = int((elev - 0.5) * 28)

    r = max(0, min(255, base_color[0] + jitter + elev_shift))
    g = max(0, min(255, base_color[1] + jitter + elev_shift))
    b = max(0, min(255, base_color[2] + jitter + elev_shift))
    return r, g, b


class Chunk:
    def __init__(self, chunk_x: int, chunk_y: int) -> None:
        self.chunk_x = chunk_x
        self.chunk_y = chunk_y
        self.elevation = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.temperature = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.moisture = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.biomes: list[list[str]] = [[""] * CHUNK_SIZE for _ in range(CHUNK_SIZE)]
        self.surface: pygame.Surface | None = None
        self._scaled_surface: pygame.Surface | None = None
        self._scaled_size: tuple[int, int] | None = None

    def generate(self, biome_gen: BiomeGenerator) -> None:
        base_wx = self.chunk_x * CHUNK_SIZE
        base_wy = self.chunk_y * CHUNK_SIZE

        self.elevation, self.temperature, self.moisture = (
            biome_gen.get_chunk_environment(base_wx, base_wy, CHUNK_SIZE)
        )

        rgb = np.zeros((CHUNK_SIZE, CHUNK_SIZE, 3), dtype=np.uint8)
        for ly in range(CHUNK_SIZE):
            wy = base_wy + ly
            for lx in range(CHUNK_SIZE):
                wx = base_wx + lx
                elev = float(self.elevation[ly, lx])
                temp = float(self.temperature[ly, lx])
                moist = float(self.moisture[ly, lx])
                biome = classify_biome(elev, temp, moist)
                self.biomes[ly][lx] = biome
                rgb[ly, lx] = _shade_tile(BIOME_COLORS[biome], elev, wx, wy)

        pixel_size = CHUNK_SIZE * TILE_SIZE
        tiny_surface = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))
        surface = pygame.transform.scale(tiny_surface, (pixel_size, pixel_size))
        surface.blit(_get_grid_overlay(), (0, 0))

        self.surface = surface.convert()
        self._scaled_surface = None
        self._scaled_size = None

    def get_scaled_surface(self, width: int, height: int) -> pygame.Surface | None:
        if self.surface is None:
            return None
        if width == self.surface.get_width() and height == self.surface.get_height():
            return self.surface
        if self._scaled_surface is None or self._scaled_size != (width, height):
            self._scaled_surface = pygame.transform.scale(self.surface, (width, height))
            self._scaled_size = (width, height)
        return self._scaled_surface
