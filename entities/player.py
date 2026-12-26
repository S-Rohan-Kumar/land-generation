import math
import pygame

from config import PLAYER_SPEED, TILE_SIZE
from core.camera import Camera


class Player:

    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        self.x = x
        self.y = y

    def move(self, dx: float, dy: float, dt: float) -> None:
        length = math.hypot(dx, dy)
        if length == 0:
            return
        self.x += (dx / length) * PLAYER_SPEED * dt
        self.y += (dy / length) * PLAYER_SPEED * dt

    def draw(self, screen: pygame.Surface, camera: Camera) -> None:
        sx, sy = camera.world_to_screen(self.x, self.y)
        radius = max(4, int(TILE_SIZE * camera.zoom * 0.4))
        pygame.draw.circle(screen, (255, 220, 70), (sx, sy), radius)
        pygame.draw.circle(screen, (25, 25, 30), (sx, sy), radius, 2)