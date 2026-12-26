import numpy as np
import pygame

from config import CHUNK_SIZE, TILE_SIZE
from generation.biome_generator import BIOME_COLORS, BiomeGenerator


class Chunk:

    def __init__(self, chunk_x: int, chunk_y: int) -> None:
        self.chunk_x = chunk_x
        self.chunk_y = chunk_y
        self.elevation = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.temperature = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.moisture = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.float32)
        self.biomes: list[list[str]] = [[""] * CHUNK_SIZE for _ in range(CHUNK_SIZE)]
        self.surface: pygame.Surface | None = None

    def generate(self, biome_gen: BiomeGenerator) -> None:
        
        pixel_size = CHUNK_SIZE * TILE_SIZE
        surface = pygame.Surface((pixel_size, pixel_size))

        base_wx = self.chunk_x * CHUNK_SIZE
        base_wy = self.chunk_y * CHUNK_SIZE

        for ly in range(CHUNK_SIZE):
            wy = base_wy + ly
            for lx in range(CHUNK_SIZE):
                wx = base_wx + lx
                elev, temp, moist, biome = biome_gen.get_environment(wx, wy)
                self.elevation[ly, lx] = elev
                self.temperature[ly, lx] = temp
                self.moisture[ly, lx] = moist
                self.biomes[ly][lx] = biome

                pygame.draw.rect(
                    surface,
                    BIOME_COLORS[biome],
                    (lx * TILE_SIZE, ly * TILE_SIZE, TILE_SIZE, TILE_SIZE),
                )

        self.surface = surface