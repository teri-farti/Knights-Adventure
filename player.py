import pygame

from effects import *
from settings import *
import math
import random
from item import Item
from objects import Tree
from combat import attack_area
from world import SwayDecor, EffectDecor


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, player_name="Hero", player_class="Ближник", initial_stats=None):
        super().__init__()
        self.player_name = player_name
        self.player_class = player_class

        self.effects_group = pygame.sprite.Group()

        initial_stats = initial_stats if initial_stats is not None else {} # Убедимся, что это словарь
        self.max_health = initial_stats.get('max_health', 100)
        self.current_health = self.max_health
        self.max_stamina = initial_stats.get('max_stamina', 100)
        self.current_stamina = self.max_stamina
        self.max_mana = initial_stats.get('max_mana', 100)
        self.current_mana = self.max_mana
        self.coins = 0
        self.is_hurt = False
        self.hurt_timer = 0
        self.hurt_duration = PLAYER_HURT_DURATION
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        self.attack_hit = False
        self.attack_animation_finished = False

        self.is_defending = False
        self.defend_timer = 0
        self.max_defend_duration = PLAYER_DEFENSE_DOURATION

        self.is_hurt = False
        self.hurt_timer = 0
        self.hurt_duration = PLAYER_HURT_DURATION

        self.is_dead = False
        self.death_animation_finished = False

        self.speed = PLAYER_SPEED
        self.jump_power = PLAYER_JUMP_STRENGTH
        self.gravity = GRAVITY
        self.vel_y = 0
        self.vel_x = 0
        self.on_ground = False
        self.facing_right = True

        self.is_attacking = False
        self.attack_cooldown_timer = 0
        self.attack_duration_timer = 3

        self.defense_cooldown_timer = 0
        self.defense_duration_timer = 1
        try:
            self.jump_sfx = pygame.mixer.Sound(SFX_PLAYER_ATTACK)
            self.attack_sfx = pygame.mixer.Sound(SFX_PLAYER_ATTACK)
            self.take_damage_sfx = pygame.mixer.Sound(SFX_ENEMY_HIT)
            self.death_sfx = pygame.mixer.Sound(SFX_ENEMY_HIT)
            self.chop_sfx = pygame.mixer.Sound(SFX_ITEM_PICKUP)
            self.hurt_sfx = pygame.mixer.Sound(SFX_ITEM_PICKUP)
        except pygame.error as e:
            print(f"Ошибка загрузки SFX игрока: {e}. Звуки будут отключены.")
            self.jump_sfx = None
            self.attack_sfx = None
            self.take_damage_sfx = None
            self.death_sfx = None
            self.chop_sfx = None
            self.hurt_sfx =  None

        self.animations = {
            'idle': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_IDLE_IMAGE}',
                                               MICKEYE_FRAMES['idle']),
            'run': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_RUN_IMAGE}',
                                              MICKEYE_FRAMES['run']),
            'walk': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_WALK_IMAGE}',
                                               MICKEYE_FRAMES['walk']),
            'jump': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_JUMP_IMAGE}',
                                               MICKEYE_FRAMES['jump']),
            'attack1': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_ATTACK1_IMAGE}',
                                                  MICKEYE_FRAMES['attack1']),
            'attack2': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_ATTACK2_IMAGE}',
                                                  MICKEYE_FRAMES['attack2']),
            'attack3': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_ATTACK3_IMAGE}',
                                                  MICKEYE_FRAMES['attack3']),
            'death': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_DEATH_IMAGE}',
                                                MICKEYE_FRAMES['death']),
            'defend': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_DEFEND_IMAGE}',
                                                 MICKEYE_FRAMES['defend']),
            'hurt': self.load_animation_frames(f'assets/images/player/{self.player_class}/{PLAYER_HURT_IMAGE}',
                                               MICKEYE_FRAMES['hurt']),
        }
        if self.player_class == 'Magician':
            self.animations = {
                'idle': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_IDLE_IMAGE}',
                                                   MAGICIAN_FRAMES['idle']),
                'run': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_RUN_IMAGE}',
                                                  MAGICIAN_FRAMES['run']),
                'walk': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_WALK_IMAGE}',
                                                   MAGICIAN_FRAMES['walk']),
                'jump': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_JUMP_IMAGE}',
                                                   MAGICIAN_FRAMES['jump']),
                'attack1': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_ATTACK1_IMAGE}',
                                                      MAGICIAN_FRAMES['attack1']),
                'attack2': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_ATTACK2_IMAGE}',
                                                      MAGICIAN_FRAMES['attack2']),
                'attack3': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_ATTACK3_IMAGE}',
                                                      MAGICIAN_FRAMES['attack3']),
                'death': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_DEATH_IMAGE}',
                                                    MAGICIAN_FRAMES['death']),
                'defend': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_DEFEND_IMAGE}',
                                                     MAGICIAN_FRAMES['defend']),
                'hurt': self.load_animation_frames(f'assets/images/player/Magician/{PLAYER_HURT_IMAGE}',
                                                   MAGICIAN_FRAMES['hurt']),
            }
        elif self.player_class == 'Dagor':
            self.animations = {
                'idle': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_IDLE_IMAGE}',
                                                   DAGOR_FRAMES['idle']),
                'run': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_RUN_IMAGE}',
                                                  DAGOR_FRAMES['run']),
                'walk': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_WALK_IMAGE}',
                                                   DAGOR_FRAMES['walk']),
                'jump': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_JUMP_IMAGE}',
                                                   DAGOR_FRAMES['jump']),
                'attack1': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_ATTACK1_IMAGE}',
                                                      DAGOR_FRAMES['attack1']),
                'attack2': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_ATTACK2_IMAGE}',
                                                      DAGOR_FRAMES['attack2']),
                'attack3': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_ATTACK3_IMAGE}',
                                                      DAGOR_FRAMES['attack3']),
                'death': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_DEATH_IMAGE}',
                                                    DAGOR_FRAMES['death']),
                'defend': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_DEFEND_IMAGE}',
                                                     DAGOR_FRAMES['defend']),
                'hurt': self.load_animation_frames(f'assets/images/player/Dagor/{PLAYER_HURT_IMAGE}',
                                                   DAGOR_FRAMES['hurt']),
            }
        self.current_animation = 'idle'
        self.frame_index = 0
        self.animation_timer = 0
        self.image = self.animations[self.current_animation][self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.hitbox = self.rect.inflate(-self.rect.width * 0.4, -self.rect.height * 0.1)

        self.attack_class_damage = initial_stats.get('attack_damage', 100)
        self.attacks_damage = {
            1: 1 * self.attack_class_damage,
            2: 3 * self.attack_class_damage,
            3: 5 * self.attack_class_damage
        }

        self.stamina_regen_rate = 0.4
        self.forms_unlocked = set()

        self.hp_lerp = self.current_health
        self.mana_lerp = self.current_mana
        self.stamina_lerp = self.current_stamina
        self.last_damage_time = 0


        self.unlocked_skills = set()
        self.level = 1
        self.exp = 0
        self.skill_points = 0
        self.ran = 100
        self.exp_to_next_level = self.level * self.ran

        self.click_count = 0
        self.click_timer = 0
        self.click_cooldown = 20
        self.active_skills = {}

        self.armor = 0

        self.form = None


        self.is_running = False
        self.run_speed = self.speed * 1.4
        self.def_speed = self.speed * 0.4

        self.pos = pygame.Vector2(self.rect.topleft)

    def load_animation_frames(self, sprite_sheet_path, num_frames):
        frames = []
        try:
            sprite_sheet = pygame.image.load(sprite_sheet_path).convert_alpha()

            if not sprite_sheet_path:
                raise ValueError("Путь к спрайт-листу не может быть пустым.")

            if not hasattr(self, 'PLAYER_SIZE') and 'PLAYER_SIZE' not in globals():
                print("Ошибка: PLAYER_SIZE не определен. Используется заглушка.")
                dummy_img = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                dummy_img.fill((255, 0, 255))
                return [dummy_img] * num_frames if num_frames > 0 else [dummy_img]

            frame_width = sprite_sheet.get_width() // num_frames
            frame_height = sprite_sheet.get_height()



            for i in range(num_frames):
                frame_surface = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame_surface.blit(sprite_sheet, (0, 0), (i * frame_width, 0, frame_width, frame_height))
                scaled_frame = pygame.transform.scale(frame_surface, PLAYER_SIZE)
                if self.player_class == 'Magician':
                    scaled_frame = pygame.transform.scale(frame_surface, (112, 112))
                frames.append(scaled_frame)

        except (pygame.error, FileNotFoundError, ValueError) as e:
            print(f"Ошибка загрузки или обработки спрайт-листа '{sprite_sheet_path}': {e}. Используются заглушки.")
            dummy_img = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
            dummy_img.fill((255, 0, 255))
            frames = [dummy_img] * num_frames if num_frames > 0 else [dummy_img]
        return frames

    def update_resource_lerp(player, dt):
        speed = 80
        for attr, lerp in [
            ("current_health", "hp_lerp"),
            ("current_mana", "mana_lerp"),
            ("current_stamina", "stamina_lerp")
        ]:
            cur = getattr(player, attr)
            val = getattr(player, lerp)
            if val > cur:
                val -= dt * speed
                if val < cur:
                    val = cur
            setattr(player, lerp, val)

    def _load_sfx(self, path):
        try:
            return pygame.mixer.Sound(path)
        except pygame.error as e:
            print(f"Ошибка загрузки SFX '{path}': {e}. Звук будет отключен.")
            return None
    def serialize(self):
        return {
            "name": self.player_name,
            "class": self.player_class,

            "x": self.rect.x,
            "y": self.rect.y,

            "health": self.current_health,
            "stamina": self.current_stamina,
            "mana": self.current_mana,

            "max_health": self.max_health,
            "max_stamina": self.max_stamina,
            "max_mana": self.max_mana,

            "attack_damage": self.attacks_damage,
            "coins": self.coins,

            "unlocked_forms": list(self.form),
            "unlocked_skills": list(self.unlocked_skills),# ТОЛЬКО ID
        }

    @staticmethod
    def deserialize(data, initial_stats):
        player = Player(
            data["x"],
            data["y"],
            data["name"],
            data["class"],
            initial_stats
        )

        player.current_health = data["health"]
        player.current_stamina = data["stamina"]
        player.current_mana = data["mana"]

        player.max_health = data["max_health"]
        player.max_stamina = data["max_stamina"]
        player.max_mana = data["max_mana"]

        player.attacks_damage = data["attack_damage"]
        player.coins = data["coins"]

        player.unlocked_forms = set(data["unlocked_forms"])

        return player

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click_count += 1
            self.click_timer = self.click_cooldown

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and self.on_ground:
                self.jump()
            for skill in self.active_skills.values():
                if event.key == skill.key and skill.can_cast(self):
                    skill.cast(self)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:
                self.defend()

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:
                self.is_defending = False





    def get_attack_damage(self, attack_type=None):
        return max(1, self.attacks_damage.get(attack_type or self.current_attack_type, 10) * getattr(self, 'damage_multiplier', 1))

    def attack(self, attack_type, camera_offset):
        if not self.is_attacking and self.attack_cooldown_timer <= 0:
            self.attack_hit = False
            if self.player_class != "Magician":
                if self.player_class == "Dagor":
                    stamina_cost = 10
                    if self.current_stamina >= stamina_cost:
                        self.current_stamina -= stamina_cost
                        self.attack_duration_timer = PLAYER_ATTACK_DURATION
                        self.attack_cooldown_timer = PLAYER_ATTACK_COOLDOWN
                        self.is_attacking = True
                        self.current_attack_type = attack_type

                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        world_mouse = pygame.Vector2(mouse_x, mouse_y) - camera_offset
                        player_center = pygame.Vector2(self.rect.center)

                        direction = (world_mouse - player_center)
                        if direction.length() == 0:
                            return
                        direction = direction.normalize()

                        self.facing_right = direction.x >= 0

                        arrow = ArrowProjectile(
                            pos=self.rect.center,
                            direction_vec=direction,
                            player=self,
                            owner="player"
                        )

                        self.effects_group.add(arrow)
                        self.effects_group.add(arrow)
                        self.current_animation = f"attack{attack_type}"
                        self.frame_index = 0
                        self.animation_timer = 0
                        if self.attack_sfx:
                            self.attack_sfx.play()
                else:
                    stamina_cost = 20
                    if self.current_stamina >= stamina_cost:
                        self.current_stamina -= stamina_cost
                        self.attack_duration_timer = PLAYER_ATTACK_DURATION
                        self.attack_cooldown_timer = PLAYER_ATTACK_COOLDOWN
                        self.is_attacking = True
                        self.current_attack_type = attack_type
                        self.current_animation = f"attack{attack_type}"
                        self.frame_index = 0
                        self.animation_timer = 0
                        if self.attack_sfx:
                            self.attack_sfx.play()

            else:
                mana_cost = 20
                if self.current_mana >= mana_cost:
                    self.current_mana -= mana_cost
                    self.attack_duration_timer = PLAYER_ATTACK_DURATION
                    self.attack_cooldown_timer = PLAYER_ATTACK_COOLDOWN
                    self.is_attacking = True
                    self.current_attack_type = attack_type

                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    world_mouse = pygame.Vector2(mouse_x, mouse_y) - camera_offset
                    player_center = pygame.Vector2(self.rect.center)

                    direction = (world_mouse - player_center)
                    if direction.length() == 0:
                        return
                    direction = direction.normalize()

                    self.facing_right = direction.x >= 0

                    arrow = RockProjectile(
                        pos=self.rect.center,
                        direction_vec=direction,
                        player=self,
                        owner="player"
                    )

                    self.effects_group.add(arrow)

                    self.effects_group.add(arrow)
                    self.current_animation = f"attack{attack_type}"
                    self.frame_index = 0
                    self.animation_timer = 0
                    if self.attack_sfx:
                        self.attack_sfx.play()

    def check_attack_hit(self, enemies, game):
        if self.is_attacking and self.frame_index >= 2 and not self.attack_hit:
            self.attack_hit = True
            attack_range = attack_area(self.rect, self.facing_right)
            self.effects_group.add(
                AttackEffect(self.rect.center, self.facing_right)
            )

            for enemy in enemies:
                if enemy.rect.colliderect(attack_range):
                    enemy.take_damage(self.get_attack_damage(self.current_attack_type))

    def defend(self):
        if self.current_stamina >= PLAYER_JUMP_STAMINA_COST:
            self.is_defending = True
            self.defense_duration_timer = PLAYER_DEFENSE_DOURATION
            self.defense_cooldown_timer = PLAYER_DEFENSE_COLDOWN
            self.current_animation = 'defend'
            self.frame_index = 0
            self.animation_timer = 0

    def to_data(self):
        return {
            "x": self.rect.x,
            "y": self.rect.y,
            "hp": self.current_health,
            "max_hp": self.max_health,
            "mana": self.current_mana,
            "max_mana": self.max_mana,
            "stamina": self.current_stamina,
            "max_stamina": self.max_stamina,
            "coins": self.coins,
            "level": self.level,
            "exp": self.exp,
            "skill_points": self.skill_points,
        }

    def jump(self):
        if self.on_ground and self.current_stamina >= PLAYER_JUMP_STAMINA_COST and self.is_defending == False :
            self.vel_y = -self.jump_power
            self.on_ground = False
            self.current_stamina -= PLAYER_JUMP_STAMINA_COST
            if self.jump_sfx:
                self.jump_sfx.play()
    def apply_effect(self, effect):
        if 'type' in effect:
            effect_type = effect['type']
            effect_value = effect.get('value', 0)
            if effect_type == 'player_buff':
                self.effects_group.add(StatusEffect(self, "buff"))
            if effect_type == 'player_debuff':
                self.effects_group.add(StatusEffect(self, "debuff"))

            if effect_type == 'heal':
                self.current_health = min(self.max_health, self.current_health + effect_value)
                print(f"Игрок вылечен на {effect_value} HP. Текущее HP: {self.current_health}")
            elif effect_type == 'restore_stamina':
                self.current_stamina = min(self.max_stamina, self.current_stamina + effect_value)
                print(f"Выносливость восстановлена на {effect_value}. Текущая выносливость: {self.current_stamina}")
            elif effect_type == 'restore_mana':
                self.current_mana = min(self.max_mana, self.current_mana + effect_value)
                print(f"Мана восстановлена на {effect_value}. Текущая мана: {self.current_mana}")
            elif effect_type == 'mana_regen':
                self.current_mana = min(self.max_mana, self.current_mana + effect_value)
                print(f"Применен эффект маны. Текущая мана: {self.current_mana}")
            elif effect_type == 'player_buff':
                if 'damage_boost' in effect_value:
                    boost_amount = effect_value['damage_boost']
                    self.attack_class_damage += boost_amount
                    print(f"Применен бафф игрока. Урон увеличен на {boost_amount}. Текущий урон: {self.attack_class_damage}")
                else:
                    print(f"Неизвестный подтип 'player_buff' или отсутствует 'damage_boost' в {effect_value}")
            elif effect_type == 'add_coins':
                self.coins += effect_value
                print(f"Добавлено {effect_value} монет. Всего монет: {self.coins}")
            else:
                print(f"Неизвестный тип эффекта: {effect_type}")

    def take_damage(self, damage):
        if self.is_dead or self.is_hurt:
            return
        self.last_damage_time = pygame.time.get_ticks()
        if self.current_health <= 0:
            return

        if self.is_defending and self.current_stamina > 0:
            actual_damage = int(damage * (random.randint(1, 5) * 0.1))
            stamina_cost = int(damage * (random.randint(5, 15) * 0.1))
            self.current_stamina = max(0, self.current_stamina - stamina_cost)
        else:
            actual_damage = damage
        actual_damage = max(1, actual_damage - self.armor)
        self.current_health -= actual_damage
        self.current_health = max(0, self.current_health)

        if self.current_health > 0:
            self.is_hurt = True
            self.hurt_timer = PLAYER_HURT_DURATION
            self.frame_index = 0
            self.animation_timer = 0
            self.current_animation = 'hurt'
            if self.hurt_sfx:
                self.hurt_sfx.play()
        else:
            self.is_dead = True
            self.current_animation = 'death'
            self.frame_index = 0
            self.animation_timer = 0
            if self.death_sfx:
                self.death_sfx.play()

    def add_coins(self, amount):
        self.coins += amount

    def unlock_form(self, form):
        self.form = form

        if form == "berserk":
            self.attack_cooldown -= 1.5

            self.defense_cooldown_timer -= 0.5
            for attack in self.attacks_damage:
                attack *= 1.7

    def update(self, tiles, enemies, objects, dt, camera_offset, game):


        if self.current_health <= 0:
            self.animate('death', loop=False)
            return

        if self.attack_cooldown_timer > 0:
            self.attack_cooldown_timer -= 1
        if self.attack_duration_timer > 0:
            self.attack_duration_timer -= 1
            if self.attack_duration_timer <= 0:
                self.is_attacking = False

        if self.defense_cooldown_timer > 0:
            self.defense_cooldown_timer -= 1
        if self.defense_duration_timer > 0:
            self.defense_duration_timer -= 1
            if self.defense_duration_timer <= 0:
                self.is_defending = False

        if self.is_hurt:
            self.hurt_timer -= 1
            if self.hurt_timer <= 0:
                self.is_hurt = False

        if not self.is_attacking and not self.is_defending:
            self.current_stamina = min(self.max_stamina, self.current_stamina + PLAYER_STAMINA_REGEN)
            self.current_mana = min(self.max_mana, self.current_mana + PLAYER_MANA_REGEN)
            self.current_health = min(self.max_health, self.current_health + PLAYER_HEALTH_REGEN)

        dx = 0
        keys = pygame.key.get_pressed()

        for obj in game.world.objects:
            if isinstance(obj, SwayDecor):
                if abs(self.rect.centerx - obj.anchor.x) < 40:
                    speed = abs(self.vel_x)
                    if speed > 0.1:
                        direction = 1 if self.vel_x > 0 else -1
                        force = direction * speed * (0.25 if self.is_running else 0.12)
                        obj.push(force)

        for skill in self.active_skills.values():
            skill.update(dt)

        if self.is_defending:
            self.current_stamina -= 1
            if self.current_stamina <= 0:
                self.is_defending = False

        if not self.is_attacking and not self.is_hurt:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                if not self.is_defending:
                    if self.is_running == True:
                        dx -= self.run_speed
                        self.current_stamina -= 1
                    else:
                        dx -= self.speed
                else:
                    dx -= self.def_speed
                self.flip_sprite = True
                self.facing_right = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                if not self.is_defending:
                    if self.is_running == True:
                        dx += self.run_speed
                        self.current_stamina -= 1
                    else:
                        dx += self.speed
                else:
                    dx += self.def_speed
                self.flip_sprite = False
                self.facing_right = True
            if keys[pygame.K_LSHIFT] and self.current_stamina > 0 and not self.is_defending:
                self.is_running = True
            else:
                self.is_running = False

            if self.on_ground and abs(self.vel_x) > 0.5:
                if random.random() < 0.05:
                    effect = EffectDecor(
                        self.rect.centerx,
                        self.rect.bottom,
                        random.choice(DECOR_REGISTRY["world"]["effect"])
                    )
                    game.world.objects.add(effect)

        if self.click_timer > 0:
            self.click_timer -= 1
        else:
            if self.click_count >= 5:
                self.attack(3, camera_offset)
            elif self.click_count >= 3:
                self.attack(2, camera_offset)
            elif self.click_count >= 1:
                self.attack(1, camera_offset)
            self.click_count = 0

        self.vel_y += self.gravity
        dy = self.vel_y

        self.pos.x += dx
        self.rect.x = round(self.pos.x)
        for tile in tiles:
            if tile.tile_type not in ('ground', 'grass'):
                continue

            if tile.rect.colliderect(self.rect):
                if dx > 0:
                    self.rect.right = tile.rect.left
                    self.pos.x = self.rect.x
                elif dx < 0:
                    self.rect.left = tile.rect.right
                    self.pos.x = self.rect.x

        self.on_ground = False
        self.pos.y += dy
        self.rect.y = round(self.pos.y)
        for tile in tiles:
            if not tile.rect.colliderect(self.rect):
                continue

            if tile.tile_type == 'water':
                self.vel_y *= 0.5
                self.vel_x *= 0.8
                self.on_ground = True
                if tile.tile_type == 'water' and random.random() < 0.02:
                    self.effects_group.add(BubbleEffect(self.rect.midbottom))
                continue

            if tile.tile_type == 'cave':
                continue

            if tile.tile_type in ('ground', 'grass'):
                if dy > 0:
                    self.rect.bottom = tile.rect.top
                    self.pos.y = self.rect.y
                    self.vel_y = 0
                    self.on_ground = True

                elif dy < 0:
                    self.rect.top = tile.rect.bottom
                    self.pos.y = self.rect.y
                    self.vel_y = 0

        if self.rect.bottom > WORLD_HEIGHT * TILE_SIZE:
            self.rect.bottom = WORLD_HEIGHT * TILE_SIZE
            self.pos.y = self.rect.y
            self.vel_y = 0
            self.on_ground = True

        if self.is_attacking:
            self.animate(self.current_animation)
        elif self.is_defending:
            self.animate('defend')
        elif self.is_hurt:
            self.animate('hurt', loop=False)
        elif not self.on_ground:
            self.animate('jump', loop=False)
        elif dx != 0 and not keys[pygame.K_LSHIFT]:
            self.animate('walk')
        elif dx != 0:
            self.animate('run' if keys[pygame.K_LSHIFT] else 'walk')
        else:
            self.animate('idle')

        self.effects_group.update(tiles, self, enemies)

    def animate(self, animation_name, loop=True):
        if animation_name not in self.animations:
            animation_name = 'idle'  # Fallback
        self.current_animation = animation_name

        current_frames = self.animations[animation_name]
        self.animation_timer += ANIMATION_SPEED
        if self.animation_timer >= len(current_frames):
            if loop:
                self.animation_timer = 0
            else:
                self.animation_timer = len(current_frames) - 1
                self.is_attacking = False
                self.is_hurt = False
                self.is_defending = False
                if animation_name == 'death':
                    return

        self.frame_index = int(self.animation_timer)
        self.image = current_frames[self.frame_index]

        if not self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)

    def pickup_items(self, items_on_ground_group, player_inventory, game):
        pickup_radius = TILE_SIZE * 1.5

        items_to_remove = []
        for item in items_on_ground_group:
            distance = math.sqrt(
                (self.rect.centerx - item.rect.centerx) ** 2 + (self.rect.centery - item.rect.centery) ** 2)
            if distance < pickup_radius:
                if player_inventory.add_item(item.item_id, 1):
                    item.play_pickup_sfx()
                    items_to_remove.append(item)

        for item in items_to_remove:
            items_on_ground_group.remove(item)
            game.quest_manager.handle_event({
                "type": "item_collected",
                "item_id": item.item_id,
                "count": player_inventory.get_item_count(item.item_id)
            })
            print(f"Подобран предмет: {item.name}")


    def gain_exp(self, amount):
        self.exp += amount
        while self.exp >= self.exp_to_next_level:
            self.exp -= self.exp_to_next_level
            self.level += 1
            self.skill_points += 1
            self.exp_to_next_level = 100 + (self.level - 1) * 40

    def draw(self, surface, offset):
        surface.blit(self.image, self.rect.topleft + offset)
        for effect in self.effects_group:
            surface.blit(effect.image, effect.rect.topleft + offset)
