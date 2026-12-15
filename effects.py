import math
import random

import pygame
from functools import lru_cache

from settings import *

@lru_cache(maxsize=64)
def load_effect(path, frames):
    sheet = pygame.image.load(path).convert_alpha()
    w = sheet.get_width() // frames
    h = sheet.get_height()
    return [
        sheet.subsurface((i * w, 0, w, h))
        for i in range(frames)
    ]

class EffectSprite(pygame.sprite.Sprite):
    def __init__(self, frames, pos, fps=0.3, loop=False):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.fps = fps
        self.loop = loop
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=pos)
        self.timer = 0

    def update(self, tiles, player, enemies):
        self.timer += self.fps
        if self.timer >= 1:
            self.timer = 0
            self.frame_index += 1

            if self.frame_index >= len(self.frames):
                if self.loop:
                    self.frame_index = 0
                else:
                    self.kill()
                    return

            self.image = self.frames[self.frame_index]

class AttackEffect(EffectSprite):
    def __init__(self, pos, facing_right):
        frames = load_effect(EFFECTS_ATTACK_IMAGE, EFFECTS_ATTACK_FRAMES)
        super().__init__(frames, pos)
        if not facing_right:
            self.frames = [pygame.transform.flip(f, True, False) for f in frames]

class FallingProjectile(pygame.sprite.Sprite):
    def __init__(
        self,
        frames,
        pos,
        direction_vec,
        damage,
        speed,
        owner,
        gravity=0.3,
        damage_func=None
    ):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=pos)


        self.velocity = pygame.Vector2(direction_vec) * speed
        self.gravity = gravity

        self.damage = damage
        self.damage_func = damage_func
        self.owner = owner
        if self.owner == "player":
            angle = -math.degrees(math.atan2(direction_vec.y, direction_vec.x))
            self.image = pygame.transform.rotate(self.image, angle)
        else:
            self.image = pygame.transform.flip(self.image, True, False)

        self.stuck = False
        self.life_timer = 30
        self.flight_timer = 240

    def update(self, tiles, player, enemies):
        if not self.stuck:
            self.flight_timer -= 1
            if self.flight_timer <= 0:
                self.kill()
                return
            self.velocity.y += self.gravity
            self.rect.x += self.velocity.x
            self.rect.y += self.velocity.y

            self.frame_index = min(self.frame_index + 0.2, len(self.frames) - 1)
            self.image = self.frames[int(self.frame_index)]

            if self.owner == "enemy":
                if self.rect.colliderect(player.rect):
                    player.take_damage(self.damage)
                    self.hit()

            elif self.owner == "player":
                for enemy in enemies:
                    if self.rect.colliderect(enemy.rect):
                        if self.damage_func:
                            self.damage_func(enemy)
                        else:
                            enemy.take_damage(self.damage)
                        self.hit()
                        break

            game = getattr(player, 'game', None)
            if game and game.current_state is game.states['playing']:
                tiles = game.world.collision_tiles(self.rect)
            for tile in tiles:
                if tile.tile_type in ("ground", "grass") and self.rect.colliderect(tile.rect):
                    self.hit()
                    break
        else:
            self.life_timer -= 1
            if self.life_timer <= 0:
                self.kill()

    def hit(self):
        self.stuck = True
        self.velocity *= 0
        self.image = self.frames[-1]

class ArrowProjectile(FallingProjectile):
    def __init__(self, pos, direction_vec, player, owner):
        frames = load_effect(EFFECTS_ARROW_IMAGE, EFFECTS_ARROW_FRAMES)

        super().__init__(
            frames=frames,
            pos=pos,
            direction_vec=direction_vec,
            damage=5,
            speed=12,
            owner=owner,
            damage_func=lambda enemy: enemy.take_damage(
                player.get_attack_damage()
            )
        )
        self.vel_y = -5

class RockProjectile(FallingProjectile):
    def __init__(self, pos, direction_vec, player, owner):
        frames = load_effect(EFFECTS_ROCK_IMAGE, EFFECTS_ROCK_FRAMES)

        super().__init__(
            frames=frames,
            pos=pos,
            direction_vec=direction_vec,
            damage=player.get_attack_damage(),
            speed=7,
            owner=owner,
            gravity=0.4
        )
        self.vel_y = -5

class EnemyRockProjectile(FallingProjectile):
    def __init__(self, pos, direction, damage, owner):
        frames = load_effect(EFFECTS_ROCK_IMAGE, EFFECTS_ROCK_FRAMES)

        super().__init__(
            frames=frames,
            pos=pos,
            direction_vec=(direction, -0.25),
            damage=damage,
            speed=7,
            owner=owner,
            gravity=0.3
        )
        self.vel_y = -5

class StatusEffect(EffectSprite):
    def __init__(self, target, effect_type):
        img = EFFECTS_BAFF_IMAGE if effect_type == "buff" else EFFECTS_DISBAFF_IMAGE
        frames = load_effect(img, EFFECTS_BAFF_FRAMES)
        super().__init__(frames, target.rect.midtop, loop=True)
        self.target = target

    def update(self, tiles, player, enemies):
        super().update(tiles, player, enemies)
        self.rect.midbottom = self.target.rect.midtop

class BubbleEffect(EffectSprite):
    def __init__(self, pos):
        frames = load_effect(EFFECTS_BUBBLE_IMAGE, EFFECTS_BUBBLE_FRAMES)
        super().__init__(frames, pos, fps=0.2)
        self.speed = random.randint(1, 3)

    def update(self, tiles, player, enemies):
        super().update(tiles, player, enemies)
        self.rect.y -= self.speed

class BiteEffect(EffectSprite):
    def __init__(self, pos, facing_right):
        frames = load_effect(EFFECTS_MOUTH_IMAGE, EFFECTS_MOUTH_FRAMES)
        if not facing_right:
            frames = [pygame.transform.flip(f, True, False) for f in frames]
        super().__init__(frames, pos)

class EnemyBuffEffect(EffectSprite):
    def __init__(self, enemy):
        frames = load_effect(EFFECTS_BAFF_IMAGE, EFFECTS_BAFF_FRAMES)
        super().__init__(frames, enemy.rect.midtop, loop=True)
        self.enemy = enemy

    def update(self, tiles, player, enemies):
        super().update(tiles, player, enemies)
        if not self.enemy.alive():
            self.kill()
        else:
            self.rect.midbottom = self.enemy.rect.midtop
