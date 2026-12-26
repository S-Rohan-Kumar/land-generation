import numpy as np

from generation.noise_generator import NoiseGenerator

BIOME_COLORS: dict[str, tuple[int, int, int]] = {
    "deep_ocean": (20, 55, 115),
    "shallow_water": (45, 105, 175),
    "beach": (225, 210, 150),
    "desert": (215, 185, 110),
    "grassland": (105, 175, 85),
    "forest": (45, 120, 60),
    "rocky_hills": (120, 120, 110),
    "rocky_mountains": (130, 130, 140),
    "snowy_mountains": (235, 240, 245),
}

def classify_biome(elevation: float, temperature: float, moisture: float) -> str:
    if elevation < 0.30:
        return "deep_ocean"
    if elevation < 0.38:
        return "shallow_water"
    if elevation < 0.44:
        return "beach"
    
    if elevation >= 0.70:
        if temperature < 0.46:
            return "snowy_mountains"
        return "rocky_mountains"

    if elevation >= 0.60:
        return "rocky_hills"

    if moisture < 0.42:
        return "desert"
    if moisture >= 0.54:
        return "forest"
    return "grassland"

class BiomeGenerator:
    def __init__(
        self,
        elevation_noise: NoiseGenerator,
        temperature_noise: NoiseGenerator,
        moisture_noise: NoiseGenerator,
    ) -> None:
        self.elevation_noise = elevation_noise
        self.temperature_noise = temperature_noise
        self.moisture_noise = moisture_noise

    def get_environment(self, wx: int, wy: int) -> tuple[float, float, float, str]:
        elevation = self.elevation_noise.sample(wx, wy)
        raw_temp = self.temperature_noise.sample(wx, wy)
        moisture = self.moisture_noise.sample(wx, wy)

        temperature = max(0.0, raw_temp - max(0.0, elevation - 0.50) * 0.65)
        biome = classify_biome(elevation, temperature, moisture)
        return elevation, temperature, moisture, biome

    def get_chunk_environment(
        self, base_wx: int, base_wy: int, size: int
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        elevation = self.elevation_noise.sample_grid(base_wx, base_wy, size)
        raw_temp = self.temperature_noise.sample_grid(base_wx, base_wy, size)
        moisture = self.moisture_noise.sample_grid(base_wx, base_wy, size)
        cooling = np.maximum(0.0, elevation - 0.50) * 0.65
        temperature = np.maximum(0.0, raw_temp - cooling).astype(np.float32)
        return elevation, temperature, moisture