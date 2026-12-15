from localization import Font, t as tr, UserText, fit_image
from assets_cache import enemy_frames
from effects import *
from settings import *
import random



class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type, difficulty_level=0):
        super().__init__()
        self.enemy_type = enemy_type
        self.difficulty_level = difficulty_level


        if self.enemy_type == 'goblin':
            self.health = GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = GOBLIN_DAMAGE + difficulty_level * 3 * random.uniform(.5, 1.5)
            self.speed = GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = GOBLIN_IDLE_IMAGE
            self.run_image_path = GOBLIN_RUN_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['goblin_idle'], 'run': ANIMATION_FRAMES['goblin_run']}
            self.size = (63 , 48)

        elif self.enemy_type == 'night_goblin':
            self.health = NIGHT_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = NIGHT_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = NIGHT_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = NIGHT_GOBLIN_IDLE_IMAGE
            self.run_image_path = NIGHT_GOBLIN_RUN_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['night_goblin_idle'],
                                     'run': ANIMATION_FRAMES['night_goblin_run']}
            self.size = (63, 63)
        elif self.enemy_type == 'ork':
            self.health = ORK_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = ORK_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = ORK_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = ORK_IDLE_IMAGE
            self.run_image_path = ORK_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'dvarf':
            self.health = DVARF_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = DVARF_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = DVARF_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = DVARF_IDLE_IMAGE
            self.run_image_path = DVARF_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'elf':
            self.health = ELF_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = ELF_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = ELF_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = ELF_IDLE_IMAGE
            self.run_image_path = ELF_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'vedm':
            self.health = VEDM_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = VEDM_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = VEDM_GOBLIN_SPEED + min(difficulty_level, 5) * .15
            self.idle_image_path = VEDM_IDLE_IMAGE
            self.run_image_path = VEDM_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'mag':
            self.health = MAG_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = MAG_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = MAG_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = MAG_IDLE_IMAGE
            self.run_image_path = MAG_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'gnom':
            self.health = GNOM_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = GNOM_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = GNOM_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = GNOM_IDLE_IMAGE
            self.run_image_path = GNOM_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'vampir':
            self.health = VAMPIR_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = VAMPIR_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = VAMPIR_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = VAMPIR_IDLE_IMAGE
            self.run_image_path = VAMPIR_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)
        elif self.enemy_type == 'oboroten':
            self.health = OBOROTEN_GOBLIN_HEALTH + difficulty_level * 7 * random.uniform(.5, 1.5)
            self.damage = OBOROTEN_GOBLIN_DAMAGE + difficulty_level * 3* random.uniform(.5, 1.5)
            self.speed = OBOROTEN_GOBLIN_SPEED + difficulty_level * random.uniform(.5, 1.5)
            self.idle_image_path = OBOROTEN_IDLE_IMAGE
            self.run_image_path = OBOROTEN_IDLE_IMAGE
            self.animation_frames = {'idle': ANIMATION_FRAMES['enemy_idle'],
                                     'run': ANIMATION_FRAMES['enemy_idle']}
            self.size = (63, 63)

        self.health = max(20, round(self.health * .82))
        self.damage = max(2, round(self.damage * .8))
        self.speed = min(3.6, self.speed * .8)
        self.max_health = self.health
        self.current_health = self.health

        self.animations = {
            'idle': self.load_animation_frames(self.idle_image_path, self.animation_frames['idle']),
            'run': self.load_animation_frames(self.run_image_path, self.animation_frames['run'])
        }
        self.current_animation = 'run'
        self.frame_index = 0
        self.animation_timer = 0
        self.image = self.animations[self.current_animation][self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))

        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True

        self.target = None
        self.attack_cooldown_duration = 60
        self.invincibility_timer = 0
        self.is_hurt = False
        self.hurt_timer = 0
        # для дальников
        self.attack_range = 350
        self.min_distance = 120

        self.hit_sfx = pygame.mixer.Sound(SFX_ENEMY_HIT)


        self.direction = 1
        self.patrol_distance = 200
        self.patrol_origin = self.rect.x
        self.vision_radius = 500

        self.is_attacking = False
        self.attack_cooldown_timer = 0
        self.attack_cooldown = 110
        self.windup_timer = 0
        self.windup_aim = None

        self.reaction_jump_chance = 0.6
        self.reaction_jump_timer = 0
        self.player_was_jumping = False

        self.effects_group = pygame.sprite.Group()

        self.want_jump = False

        self.buffed = False

        self.state = 'patrol'
        self.lost_player_timer = 0

        self.patrol_origin = self.rect.x
        self.patrol_distance = random.randint(50, 300)

    def load_animation_frames(self, image_path, num_frames):
        return enemy_frames(image_path, num_frames, self.size)

    def set_target(self, target):
        self.target = target

    def update(self, player_rect, tiles, day_phase, player_on_ground, Player, enemies):

        self.effects_group.update(tiles, Player, enemies)

        tiles = list(tiles)
        self._nearby_tiles = tiles
        self.update_timers()
        if self.current_health <= 0:
            return


        if self.enemy_type == 'night_goblin' and day_phase == 'day':
            self.kill()
            return
        elif self.enemy_type == 'goblin' and day_phase == 'night':
            pass


        if self.invincibility_timer > 0:
            self.invincibility_timer -= 1


        if self.is_hurt:
            self.hurt_timer += 1
            if self.hurt_timer > 10:
                self.is_hurt = False





        self.vel_x = 0
        self.apply_gravity()


        if self.state == 'patrol':
            if self.sees_player(player_rect):
                self.state = 'chase'

        elif self.state == 'chase':
            if self.sees_player(player_rect):
                self.lost_player_timer = 0
            else:
                self.lost_player_timer += 1
                if self.lost_player_timer > 60:
                    self.state = 'patrol'
                    self.patrol_origin = self.rect.x
                    self.patrol_distance = random.randint(50, 300)


        if self.state == 'patrol':
            self.patrol()
        elif self.state == 'chase':
            self.chase_player(player_rect)

        if self.is_wall_ahead(tiles) and self.on_ground:
            self.jump()

        # Avoid blindly walking into a drop; jump towards reachable ledges.
        if self.on_ground and self.vel_x:
            foot = pygame.Rect(self.rect.centerx + (40 if self.vel_x > 0 else -44), self.rect.bottom + 5, 6, 70)
            support = any(t.tile_type in ('ground', 'grass') and foot.colliderect(t.rect) for t in tiles)
            if not support:
                if self.state == 'chase' and abs(player_rect.centerx - self.rect.centerx) < 190:
                    self.jump()
                else:
                    self.vel_x = 0
                    self.direction *= -1
        if self.windup_timer:
            self.vel_x = 0
        self.rect.x += self.vel_x
        self.check_collision_x(tiles)

        self.rect.y += self.vel_y
        self.check_collision_y(tiles)


        if not self.on_ground:
            self.current_animation = 'run'
        elif self.vel_x != 0:
            self.current_animation = 'run'


        self.animate()

    def sees_player(self, player_rect):
        distance = abs(self.rect.centerx - player_rect.centerx)
        return distance <= self.vision_radius and abs(player_rect.centery - self.rect.centery) < 230

    def chase_player(self, player_rect):
        distance_x = player_rect.centerx - self.rect.centerx
        distance = abs(distance_x)

        self.direction = 1 if distance_x > 0 else -1
        self.facing_right = self.direction == 1
        vertical = player_rect.centery - self.rect.centery
        if abs(vertical) > 45 and distance < 170:
            self.vel_x = self.direction * self.speed
            if vertical < -35 and self.on_ground:
                self.jump()
            return


        if self.enemy_type in ("mag", "vedm"):


            if distance < self.min_distance:
                self.vel_x = -self.direction * self.speed


            elif self.min_distance <= distance <= self.attack_range:
                self.vel_x = 0
                ray = pygame.Rect(min(self.rect.centerx, player_rect.centerx), self.rect.centery - 3,
                                  max(1, distance), 6)
                blocked = any(t.tile_type in ('grass', 'ground') and ray.colliderect(t.rect)
                              for t in getattr(self, '_nearby_tiles', []))
                if self.attack_cooldown_timer <= 0 and not blocked and abs(player_rect.centery - self.rect.centery) < 100:
                    self.attack()


            else:
                self.vel_x = self.direction * self.speed


        else:
            if distance > (self.rect.width + player_rect.width) / 2 - 8:
                self.vel_x = self.direction * self.speed
            else:
                self.vel_x = 0
                if self.attack_cooldown_timer <= 0:
                    self.attack()

    def patrol(self):
        self.vel_x = self.direction * self.speed

        if abs(self.rect.x - self.patrol_origin) > self.patrol_distance:
            self.direction *= -1
            self.facing_right = not self.facing_right
            self.patrol_origin = self.rect.x
            self.patrol_distance = random.randint(50, 300)

    def attack(self):
        if self.windup_timer or self.attack_cooldown_timer > 0:
            return
        self.windup_timer = 22
        self.attack_cooldown_timer = self.attack_cooldown

    def release_attack(self):
        self.is_attacking = True
        self.attack_cooldown_timer = self.attack_cooldown

        pos = self.rect.centerx + (30 if self.facing_right else -30), self.rect.centery

        if self.enemy_type in ('oboroten', 'vampir'):
            self.effects_group.add(BiteEffect(pos, self.facing_right))
        elif self.enemy_type in ('mag', 'vedm'):
            self.effects_group.add(
                EnemyRockProjectile(
                    pos,
                    1 if self.facing_right else -1,
                    self.damage,
                    "enemy"
                )
            )



        else:
            self.effects_group.add(AttackEffect(pos, self.facing_right))

    def update_timers(self):
        if self.windup_timer > 0:
            self.windup_timer -= 1
            if self.windup_timer == 0:
                self.release_attack()
        if self.attack_cooldown_timer > 0:
            self.attack_cooldown_timer -= 1
        if self.attack_cooldown_timer < self.attack_cooldown - 12:
            self.is_attacking = False

    def apply_gravity(self):
        self.vel_y += GRAVITY
        if self.vel_y > 15 * 1.5:
            self.vel_y = 15 * 1.5

    def handle_movement(self, player_rect):
        self.vel_x = 0
        if self.target:
            if self.target.rect.x < self.rect.x:
                self.vel_x = -self.speed
                self.facing_right = False
                self.current_animation = 'run'
            elif self.target.rect.x > self.rect.x:
                self.vel_x = self.speed
                self.facing_right = True
                self.current_animation = 'run'
            else:
                self.current_animation = 'run'
        else:
            self.current_animation = 'run'

        self.rect.x += self.vel_x

    def take_damage(self, amount):
        if self.current_health <= 0 or self.invincibility_timer > 0:
            return False
        self.current_health = max(0, self.current_health - max(0, amount))
        self.invincibility_timer = 12
        return self.current_health <= 0

    def play_death_sfx(self):
        pass

    def spawn_loot(self):
        from item import Item
        return [Item(self.rect.centerx, self.rect.centery, 'gold_coin')]

    def is_wall_ahead(self, tiles):
        sensor = self.rect.copy()
        sensor.width = 4

        if self.vel_x > 0:
            sensor.left = self.rect.right
        elif self.vel_x < 0:
            sensor.right = self.rect.left
        else:
            return False

        for tile in tiles:
            if tile.tile_type in ('ground', 'grass') and sensor.colliderect(tile.rect):
                return True
        return False

    def check_collision_x(self, tiles):
        for tile in tiles:
            if tile.tile_type not in ('ground', 'grass'):
                continue

            if tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right

                self.vel_x = 0

                if self.on_ground:
                    self.want_jump = True

    def jump(self):
        self.vel_y = -PLAYER_JUMP_STRENGTH
        self.on_ground = False

    def check_collision_y(self, tiles):
        self.on_ground = False
        for tile in tiles:
            if not tile.rect.colliderect(self.rect):
                continue
            if tile.tile_type == 'water':
                self.vel_y *= 0.4
                self.vel_x *= 0.5
                self.on_ground = True

                if random.random() < 0.02:
                    self.effects_group.add(
                        BubbleEffect(self.rect.midbottom)
                    )
                continue

            if tile.tile_type == 'cave':
                continue
            if tile.tile_type in ('ground', 'grass'):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0




    def animate(self):
        current_frames = self.animations[self.current_animation]
        self.animation_timer += ANIMATION_SPEED
        if self.animation_timer >= len(current_frames):
            self.animation_timer = 0
        self.frame_index = int(self.animation_timer)
        self.image = current_frames[self.frame_index]

        if not self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)

    def draw(self, surface, offset):
        surface.blit(self.image, self.rect.topleft + offset)
        for effect in self.effects_group:
            surface.blit(effect.image, effect.rect.topleft + offset)
        if self.windup_timer:
            pygame.draw.circle(surface, (245, 163, 76), (self.rect.centerx + offset.x, self.rect.top - 20 + offset.y), 5)


        if self.current_health > 0:
            health_bar_width = self.rect.width
            health_bar_height = 5
            health_bar_x = self.rect.x + offset.x
            health_bar_y = self.rect.y + offset.y - 10

            pygame.draw.rect(surface, (255, 0, 0), (health_bar_x, health_bar_y, health_bar_width, health_bar_height))

            current_health_width = int((self.current_health / self.max_health) * health_bar_width)
            pygame.draw.rect(surface, (0, 255, 0),
                             (health_bar_x, health_bar_y, current_health_width, health_bar_height))

            font = pygame.font.SysFont(None, 18)
            text = font.render(f"{int(self.current_health)} / {self.max_health}", True, (200, 200, 200))
            surface.blit(text, (health_bar_x + health_bar_width // 2 - text.get_width() // 2, health_bar_y - 14))


class BossEnemy(pygame.sprite.Sprite):
    """Three phases, visible windup, one hit per swing, punishable recovery."""
    def __init__(self, x, y):
        super().__init__()
        self.enemy_type = 'boss'
        self.difficulty_level = 0
        self.max_health = self.current_health = BOSS_HEALTH
        self.damage = BOSS_DAMAGE
        self.speed = BOSS_SPEED
        self.animations = {name: self.load_animation(path, ANIMATION_FRAMES['boss_' + name])
                           for name, path in [('idle', BOSS_IDLE_IMAGE),
                                              ('attack', BOSS_ATTACK_IMAGE), ('death', BOSS_DEATH_IMAGE)]}
        self.state = 'idle'
        self.image = self.animations['idle'][0]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.facing_right = True
        self.vel_x = self.vel_y = 0
        self.on_ground = False
        self.dead = False
        self.is_attacking = False
        self.phase = 1
        self.action = 'chase'
        self.timer = 1.0
        self.invincibility_timer = 0
        self.frame_index = self.animation_timer = 0
        self.attack_number = 0
        self.attack_kind = 'slash'
        self.aim_x = x
        self.death_sfx = self.safe_sound(SFX_BOSS_DEATH)
        self.hit_sfx = self.safe_sound(SFX_BOSS_HIT)
        self.attack_sfx = self.safe_sound(SFX_BOSS_ATTACK)

    @staticmethod
    def safe_sound(path):
        try:
            return pygame.mixer.Sound(path)
        except (pygame.error, FileNotFoundError):
            return None

    @staticmethod
    def load_animation(path, count):
        sheet = pygame.image.load(path).convert_alpha()
        w, h = sheet.get_width() // count, sheet.get_height()
        return [pygame.transform.scale(sheet.subsurface((i*w, 0, w, h)), (160, 160))
                for i in range(count)]

    def take_damage(self, damage):
        if self.dead or self.invincibility_timer > 0:
            return False
        self.current_health = max(0, self.current_health - max(0, damage))
        self.invincibility_timer = .12
        if self.hit_sfx:
            self.hit_sfx.play()
        if self.current_health <= 0:
            self.dead = True
            self.state = 'death'
            self.animation_timer = 0
            if self.death_sfx:
                self.death_sfx.play()
            return True
        return False

    def update(self, rect, tiles, dt, on_ground=True, player=None, enemies=None):
        dt = min(dt, .05)
        self.invincibility_timer = max(0, self.invincibility_timer - dt)
        self.animation_timer += dt * 8
        if self.dead:
            self.animate(False)
            return
        self.phase = 3 if self.current_health <= self.max_health * .3 else (2 if self.current_health <= self.max_health * .7 else 1)
        self.timer -= dt
        self.vel_x = 0
        self.is_attacking = False
        self.facing_right = rect.centerx >= self.rect.centerx
        distance = abs(rect.centerx - self.rect.centerx)
        if self.action == 'chase':
            self.state = 'idle'
            if distance > 100:
                self.vel_x = (1 if self.facing_right else -1) * self.speed * (1 + self.phase * .15)
            if self.timer <= 0 and distance < 420:
                self.attack_number += 1
                self.attack_kind = 'wave' if self.phase >= 2 and self.attack_number % 3 == 0 else 'slash'
                self.action = 'windup'
                self.timer = .85 if self.attack_kind == 'wave' else .65 - self.phase * .06
                self.aim_x = rect.centerx
                self.animation_timer = 0
        elif self.action == 'windup':
            self.state = 'attack'
            if self.timer <= 0:
                self.is_attacking = True
                hit = (distance < 310 and on_ground) if self.attack_kind == 'wave' else self.rect.inflate(120, 25).colliderect(rect)
                if hit and player is not None:
                    player.take_damage(self.damage * (1.25 if self.attack_kind == 'wave' else 1))
                if self.attack_sfx:
                    self.attack_sfx.play()
                self.action = 'recover'
                self.timer = .9 if self.phase == 1 else .65
        elif self.action == 'recover' and self.timer <= 0:
            self.action = 'chase'
            self.timer = .65 if self.phase < 3 else .25
        self.rect.x += round(self.vel_x * dt * 60)
        for tile in tiles:
            if tile.tile_type in ('ground', 'grass') and tile.rect.colliderect(self.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
        self.vel_y = min(15, self.vel_y + GRAVITY * dt * 60)
        self.rect.y += round(self.vel_y * dt * 60)
        self.on_ground = False
        for tile in tiles:
            if tile.tile_type in ('ground', 'grass') and tile.rect.colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                self.vel_y = 0
        self.animate()

    def animate(self, loop=True):
        frames = self.animations[self.state]
        self.frame_index = int(self.animation_timer) % len(frames) if loop else min(int(self.animation_timer), len(frames) - 1)
        self.image = frames[self.frame_index]
        if not self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)

    def draw(self, surface, offset):
        surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))
        if self.action == 'windup' and not self.dead:
            radius = 310 if self.attack_kind == 'wave' else 115
            pygame.draw.line(surface, (255, 70, 60),
                             (self.rect.centerx - radius + offset.x, self.rect.bottom + offset.y - 3),
                             (self.rect.centerx + radius + offset.x, self.rect.bottom + offset.y - 3), 5)
            text = Font(FONT_PATH, 20).render('ПРЫГАЙ!' if self.attack_kind == 'wave' else 'ОТСТУПИ!', True, (255, 90, 70))
            surface.blit(text, (self.rect.centerx + offset.x - text.get_width() // 2, self.rect.top + offset.y - 25))
        if not self.dead:
            x, y = self.rect.x + offset.x, self.rect.y + offset.y - 12
            pygame.draw.rect(surface, (70, 20, 20), (x, y, self.rect.width, 7))
            pygame.draw.rect(surface, (210, 60, 60), (x, y, self.rect.width * self.current_health / self.max_health, 7))
