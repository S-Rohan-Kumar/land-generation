"""Manages active chunks, coordinate mapping, caching, and eviction."""

import math

from config import CHUNK_SIZE, MAX_ACTIVE_CHUNKS, RENDER_RADIUS
from generation.biome_generator import BiomeGenerator
from world.chunk import Chunk


class WorldManager:
    def __init__(self, biome_gen: BiomeGenerator) -> None:
        self.biome_gen = biome_gen
        self.chunks: dict[tuple[int, int], Chunk] = {}

    @staticmethod
    def world_to_chunk(wx: int, wy: int) -> tuple[int, int]:
        return wx // CHUNK_SIZE, wy // CHUNK_SIZE

    @staticmethod
    def world_to_local(wx: int, wy: int) -> tuple[int, int]:
        cx, cy = WorldManager.world_to_chunk(wx, wy)
        return wx - cx * CHUNK_SIZE, wy - cy * CHUNK_SIZE

    def update(
        self,
        center_wx: float,
        center_wy: float,
        max_new_chunks: int | None = 1,
    ) -> None:
        center_cx, center_cy = self.world_to_chunk(
            math.floor(center_wx), math.floor(center_wy)
        )

        missing: list[tuple[int, int]] = []
        for cy in range(center_cy - RENDER_RADIUS, center_cy + RENDER_RADIUS + 1):
            for cx in range(center_cx - RENDER_RADIUS, center_cx + RENDER_RADIUS + 1):
                if (cx, cy) not in self.chunks:
                    missing.append((cx, cy))

        missing.sort(
            key=lambda pos: (pos[0] - center_cx) ** 2 + (pos[1] - center_cy) ** 2
        )
        if max_new_chunks is not None:
            missing = missing[:max_new_chunks]

        for cx, cy in missing:
            chunk = Chunk(cx, cy)
            chunk.generate(self.biome_gen)
            self.chunks[(cx, cy)] = chunk

        self._evict_distant_chunks(center_cx, center_cy)

    def _evict_distant_chunks(self, center_cx: int, center_cy: int) -> None:
        if len(self.chunks) <= MAX_ACTIVE_CHUNKS:
            return

        sorted_coords = sorted(
            self.chunks.keys(),
            key=lambda pos: (pos[0] - center_cx) ** 2 + (pos[1] - center_cy) ** 2,
            reverse=True,
        )
        while len(self.chunks) > MAX_ACTIVE_CHUNKS:
            farthest = sorted_coords.pop(0)
            del self.chunks[farthest]

    def get_visible_chunks(self, center_wx: float, center_wy: float) -> list[Chunk]:
        center_cx, center_cy = self.world_to_chunk(
            math.floor(center_wx), math.floor(center_wy)
        )
        visible: list[Chunk] = []
        for cy in range(center_cy - RENDER_RADIUS, center_cy + RENDER_RADIUS + 1):
            for cx in range(center_cx - RENDER_RADIUS, center_cx + RENDER_RADIUS + 1):
                chunk = self.chunks.get((cx, cy))
                if chunk is not None:
                    visible.append(chunk)
        return visible

    def get_tile_info(self, wx: int, wy: int) -> tuple[float, float, float, str]:
        cx, cy = self.world_to_chunk(wx, wy)
        chunk = self.chunks.get((cx, cy))
        if chunk is not None:
            lx, ly = self.world_to_local(wx, wy)
            return (
                float(chunk.elevation[ly, lx]),
                float(chunk.temperature[ly, lx]),
                float(chunk.moisture[ly, lx]),
                chunk.biomes[ly][lx],
            )
        return self.biome_gen.get_environment(wx, wy)