from generation.noise_generator import NoiseGenerator

TERRAIN_COLORS: dict[str, tuple[int, int, int]] = {
    "deep_ocean": (20, 55, 115),
    "shallow_water": (45, 105, 175),
    "beach": (225, 210, 150),
    "plains": (90, 165, 85),
    "hills": (110, 130, 80),
    "mountains": (145, 145, 155),
}


def classify_elevation(elevation: float) -> str:
    
    if elevation < 0.30:
        return "deep_ocean"
    if elevation < 0.38:
        return "shallow_water"
    if elevation < 0.44:
        return "beach"
    if elevation < 0.65:
        return "plains"
    if elevation < 0.80:
        return "mountains" if elevation >= 0.80 else "hills"
    return "mountains"


class TerrainGenerator:

    def __init__(self, elevation_noise: NoiseGenerator) -> None:
        self.elevation_noise = elevation_noise

    def get_terrain(self, wx: int, wy: int) -> tuple[float, str]:
        elevation = self.elevation_noise.sample(wx, wy)
        return elevation, classify_elevation(elevation)