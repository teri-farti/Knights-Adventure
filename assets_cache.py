"""Share immutable source images and animation frames across entity instances."""
from functools import lru_cache
import pygame


@lru_cache(maxsize=256)
def load_image(path):
    return pygame.image.load(path).convert_alpha()


@lru_cache(maxsize=128)
def enemy_frames(path, count, size):
    sheet = load_image(path)
    width = sheet.get_width() // count
    return tuple(pygame.transform.scale(sheet.subsurface((i * width, 0, width, sheet.get_height())), size)
                 for i in range(count))
