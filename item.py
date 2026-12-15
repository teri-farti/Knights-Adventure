import pygame
from settings import ITEM_DATA, TILE_SIZE, WORLD_HEIGHT
import random

class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_id):
        super().__init__()
        self.item_id = item_id
        self.data = ITEM_DATA.get(item_id)

        if not self.data:
            print(f"Ошибка: Неизвестный Item ID: {item_id}. Создание заглушки.")
            self.data = {
                'name': 'Неизвестный предмет',
                'icon': None,
                'world_sprite': None,
                'description': 'Это неизвестный предмет.',
                'on_pickup_sfx': None,
                'max_stack': 1,
                'effect': {}
            }

        self.name = self.data['name']
        self.description = self.data['description']
        self.max_stack = self.data['max_stack']
        self.effect = self.data['effect']

        self.image = self._load_world_sprite()
        self.rect = self.image.get_rect(center=(x, y))

        self.vel_y = random.uniform(-5, -10)
        self.vel_x = random.uniform(-2, 2)
        self.gravity = 0.5

        self.pickup_sfx = self._load_pickup_sfx()
        self.use_sfx = self._load_use_sfx()

    def _load_world_sprite(self):
        try:
            if self.data['world_sprite']:
                img = pygame.image.load(self.data['world_sprite']).convert_alpha()
                return pygame.transform.scale(img, (TILE_SIZE // 2, TILE_SIZE // 2))
            else:
                raise FileNotFoundError(f"World sprite path is None for item {self.item_id}.")
        except (pygame.error, FileNotFoundError) as e:
            print(f"Ошибка загрузки мирового спрайта для '{self.item_id}': {e}. Используется заглушка.")
            img = pygame.Surface((TILE_SIZE // 2, TILE_SIZE // 2), pygame.SRCALPHA)
            img.fill((255, 0, 255))
            return img

    def _load_pickup_sfx(self):
        try:
            if self.data['on_pickup_sfx']:
                return pygame.mixer.Sound(self.data['on_pickup_sfx'])
            else:
                return None
        except pygame.error as e:
            print(f"Ошибка загрузки звука подбора для '{self.item_id}': {e}. Звук будет отключен.")
            return None

    def _load_use_sfx(self):
        try:
            if 'on_use_sfx' in self.data and self.data['on_use_sfx']:
                return pygame.mixer.Sound(self.data['on_use_sfx'])
            else:
                return None
        except pygame.error as e:
            print(f"Ошибка загрузки звука использования для '{self.item_id}': {e}. Звук будет отключен.")
            return None

    def get_icon(self):
        try:
            if self.data['icon']:
                img = pygame.image.load(self.data['icon']).convert_alpha()
                return pygame.transform.scale(img, (TILE_SIZE // 2, TILE_SIZE // 2))
            else:
                raise FileNotFoundError(f"Icon path is None for item {self.item_id}.")
        except (pygame.error, FileNotFoundError) as e:
            print(f"Ошибка загрузки иконки для '{self.item_id}': {e}. Используется заглушка.")
            img = pygame.Surface((TILE_SIZE // 2, TILE_SIZE // 2), pygame.SRCALPHA)
            img.fill((255, 0, 255))
            return img

    def play_pickup_sfx(self):
        if self.pickup_sfx:
            self.pickup_sfx.play()

    def play_use_sfx(self):
        if self.use_sfx:
            self.use_sfx.play()

    def update(self, tiles=()):
        self.vel_y += self.gravity
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        for tile in tiles:
            if tile.tile_type in ('ground', 'grass') and self.rect.colliderect(tile.rect) and self.vel_y > 0:
                self.rect.bottom = tile.rect.top
                self.vel_y = 0
                break
        self.vel_x *= 0.95
        if self.rect.top > WORLD_HEIGHT * TILE_SIZE + 100:
            self.kill()
