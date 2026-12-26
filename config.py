"""Central configuration constants for the Infinite World Generator."""

# Window & loop settings
SCREEN_WIDTH: int = 1024
SCREEN_HEIGHT: int = 768
FPS: int = 60
WINDOW_TITLE: str = "Infinite World Generator"
BG_COLOR: tuple[int, int, int] = (20, 24, 32)

# World & camera settings
TILE_SIZE: int = 16
CAMERA_SPEED: float = 15.0  # tiles per second

# Chunk & world management settings
CHUNK_SIZE: int = 32
RENDER_RADIUS: int = 2
MAX_ACTIVE_CHUNKS: int = 64