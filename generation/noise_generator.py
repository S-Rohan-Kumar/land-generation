from opensimplex import OpenSimplex

class NoiseGenerator:

    def __init__(
        self,
        seed: int,
        scale: float = 60.0,
        octaves: int = 4,
        persistence: float = 0.5,
        lacunarity: float = 2.0,
    ) -> None:
        self.noise = OpenSimplex(seed=seed)
        self.scale = scale
        self.octaves = octaves
        self.persistence = persistence
        self.lacunarity = lacunarity

    def sample(self, wx: float, wy: float) -> float:
        total = 0.0
        amplitude = 1.0
        frequency = 1.0
        max_amplitude = 0.0

        for _ in range(self.octaves):
            nx = (wx / self.scale) * frequency
            ny = (wy / self.scale) * frequency
            total += self.noise.noise2(nx, ny) * amplitude
            max_amplitude += amplitude
            amplitude *= self.persistence
            frequency *= self.lacunarity

        normalized = (total / max_amplitude + 1.0) / 2.0
        return max(0.0, min(1.0, normalized))