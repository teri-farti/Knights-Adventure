import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, WORLD_WIDTH, WORLD_HEIGHT, TILE_SIZE

class Camera:
    def __init__(self, target):
        self.target = target
        self.offset = pygame.Vector2()

    def update(self):
        self.offset.x = -(self.target.rect.centerx - SCREEN_WIDTH // 2)
        self.offset.y = -(self.target.rect.centery - SCREEN_HEIGHT // 2)

        self.offset.x = min(0, self.offset.x)
        self.offset.y = min(0, self.offset.y)

        width = self.target.game.world.width if hasattr(self.target, "game") else WORLD_WIDTH
        self.offset.x = max(-(width * TILE_SIZE - SCREEN_WIDTH), self.offset.x)
        self.offset.y = max(-(WORLD_HEIGHT * TILE_SIZE - SCREEN_HEIGHT), self.offset.y)

    def get_view_rect(self):
        return pygame.Rect(
            -self.offset.x,
            -self.offset.y,
            SCREEN_WIDTH,
            SCREEN_HEIGHT
        )
