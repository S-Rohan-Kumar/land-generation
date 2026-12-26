import math

from config import MAX_ZOOM, MIN_ZOOM, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_SIZE, ZOOM_STEP


class Camera:

    def __init__(self, x: float = 0.0, y: float = 0.0, zoom: float = 1.0) -> None:
        self.x = x
        self.y = y
        self.zoom = zoom

    def world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        screen_x = int((wx - self.x) * TILE_SIZE * self.zoom + SCREEN_WIDTH / 2)
        screen_y = int((wy - self.y) * TILE_SIZE * self.zoom + SCREEN_HEIGHT / 2)
        return screen_x, screen_y

    def follow(
        self, target_x: float, target_y: float, dt: float | None = None
    ) -> None:
        if dt is None or dt <= 0.0:
            self.x = target_x
            self.y = target_y
            return
        alpha = 1.0 - math.exp(-16.0 * dt)
        self.x += (target_x - self.x) * alpha
        self.y += (target_y - self.y) * alpha

    def adjust_zoom(self, wheel_y: int) -> None:
        
        if wheel_y > 0:
            self.zoom *= ZOOM_STEP ** wheel_y
        elif wheel_y < 0:
            self.zoom /= ZOOM_STEP ** (-wheel_y)
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom))