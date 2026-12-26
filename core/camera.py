"""Camera for converting world tile coordinates into screen pixel coordinates."""

from config import CAMERA_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_SIZE


class Camera:
    """Tracks the world-space center of the view and transforms coordinates."""

    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        self.x = x
        self.y = y

    def world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        """Convert world tile coordinates (wx, wy) to screen pixels."""
        screen_x = int((wx - self.x) * TILE_SIZE + SCREEN_WIDTH / 2)
        screen_y = int((wy - self.y) * TILE_SIZE + SCREEN_HEIGHT / 2)
        return screen_x, screen_y

    def move(self, dx: float, dy: float, dt: float) -> None:
        """Move the camera by normalized direction (dx, dy) using delta time."""
        self.x += dx * CAMERA_SPEED * dt
        self.y += dy * CAMERA_SPEED * dt
