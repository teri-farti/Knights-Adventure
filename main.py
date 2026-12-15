from localization import Font, t as tr, UserText, fit_image
#main.py
import pygame
import sys
import random
import os
from runtime_paths import configure_runtime

configure_runtime()


from settings import *
from player import Player
from world import *
from camera import Camera
from enemy import Enemy, BossEnemy
from campaign import Campaign
from ending import EndingState
from music_manager import MusicManager
from item import Item
from inventory import Inventory
from game_states import MainMenuState, PlayingState, PauseState, GameOverState, CharacterCreationState, NewGameState, \
    LoadGameState, GameTime, SettingsMenuState, SkillTreeState, QuestLogState, BackgroundManager, CastleState, \
    MickeyeTree, DagorTree, MagicianTree, FormSynergySystem, MultiplayerMenuState, JoinServerState, EnemyCastleState
from game_data import GameData, save_game, load_game, has_save_file, list_save_files  # Импортируем list_save_files
from objects import *
from quest import *
from UI import *


PLAYER_SAVE_STATS = ('level', 'exp', 'exp_to_next_level', 'skill_points', 'armor', 'speed', 'run_speed', 'def_speed', 'attack_class_damage', 'attack_cooldown', 'form', 'stamina_regen_rate', 'damage_multiplier', 'potion_multiplier')


class Game:
    def __init__(self):
        from localization import load_preferences
        load_preferences()
        self.dt = 0.0
        self.autosave_timer = 0.0
        self.save_notice = ""
        self.save_notice_timer = 0.0
        self._saved_campaign_stage = 0
        pygame.init()
        pygame.mixer.init()

        self.initial_screen_width = SCREEN_WIDTH
        self.initial_screen_height = SCREEN_HEIGHT
        self.screen = pygame.display.set_mode((self.initial_screen_width, self.initial_screen_height), pygame.RESIZABLE)
        pygame.display.set_caption("Knights Adventure")
        self.clock = pygame.time.Clock()

        self.display_surface = pygame.Surface((self.initial_screen_width, self.initial_screen_height))

        self.music_manager = MusicManager()

        self.background = BackgroundManager(self)

        self.game_time = GameTime(self)
        self.ui = UIManager()

        self.quest_manager = None
        self.is_multiplayer = False
        self.is_host = False
        self.client = None
        self.server = None
        self.campaign = Campaign()
        self.network_timer = 0
        self.network_players = {}
        self.chat_messages = []

        self.states = {
            "main_menu": MainMenuState(self),
            "new_game": NewGameState(self),
            "character_creation": CharacterCreationState(self),
            "playing": PlayingState(self),
            "pause": PauseState(self),
            "game_over": GameOverState(self),
            "load_game": LoadGameState(self),
            "settings": SettingsMenuState(self),
            "skill_tree": SkillTreeState(self),
            "quest_log": QuestLogState(self),
            "castle": CastleState(self),
            "multiplayer_new": MultiplayerMenuState(self),
            "join_server": JoinServerState(self),
            "enemy_castle": EnemyCastleState(self),
            "ending": EndingState(self),
        }
        self.current_state = self.states["main_menu"]
        self.current_state.play_state_music()


        self.icon = pygame.image.load('assets/images/7529507.png').convert_alpha()
        pygame.display.set_icon(self.icon)

        self.current_screen_width = self.initial_screen_width
        self.current_screen_height = self.initial_screen_height

        self.scale_x = 1.0
        self.scale_y = 1.0





        self.current_state = None
        self.previous_state = None
        self.previous_game_state = self.states["playing"]
        self.castle_scene = None
        self.world = None
        self.player = None
        self.player_inventory = None
        self.enemies = None
        self.items_on_ground = None
        self.boss_enemy = None

        self.player_name = "Герой"
        self.player_class = "Mickeye"
        self.world_name = "Мир Приключений"

        self.current_day = 0
        self.days_passed = 0
        self.current_time_of_day_hours = 0
        self.day_phase = 'day'
        self.difficulty_level = 0
        self.boss_spawned = False
        self.boss_defeated = False

        self.current_state = self.states["main_menu"]

        self.hud_font = Font(FONT_PATH, 24)
        self.inventory_font = Font(FONT_PATH, 20)

        self.spawn_day = 1

    def set_language(self, language):
        from localization import set_language, refresh_cached_text
        set_language(language, persist=True)
        for state in self.states.values():
            if getattr(state, '_world_name_is_default', False):
                state.world_name_input = tr('Мир')
        refresh_cached_text(self)

    def change_state(self, new_state):
        if new_state is self.states['main_menu'] and getattr(self, 'is_multiplayer', False):
            self.close_network()
        if self.current_state == self.states["playing"] or self.current_state in (self.states["castle"], self.states["enemy_castle"]):
            self.previous_game_state = self.current_state
        self.previous_state = self.current_state

        self.current_state = new_state

    def reset_game_state(self):
        self.world = None
        self.player = None
        self.player_inventory = None
        self.enemies = None
        self.items_on_ground = None
        self.boss_enemy = None

        self.player_name = "Герой"
        self.player_class = "Mickeye"
        self.world_name = "Мир Приключений"

        self.current_day = 0
        self.days_passed = 0
        self.current_time_of_day_hours = 0
        self.day_phase = 'day'
        self.difficulty_level = 0
        self.boss_spawned = False
        self.boss_defeated = False
        self.campaign = Campaign()
        self.ui.close()
        self.network_players = {}
        self.chat_messages = []
        self._remote_damage, self._remote_coins, self._remote_cooldowns = {}, {}, {}
        self._received_damage = self._received_coins = 0
        self.network_timer = 0
        arena = self.states['enemy_castle']
        arena.boss = None
        arena.boss_spawned = False
        arena.exit_open = False
        self.states['castle'].king.story_index = 0
        self.spawn_day = 1
        self.autosave_timer = 0.0
        self._saved_campaign_stage = 0
    def input_new_game(self, player_name, player_class):
        self.player_name = player_name
        self.player_class = player_class

    def start_new_game(self, world_name, seed, size, difficulty):
        player_name = self.player_name
        player_class = self.player_class

        self.reset_game_state()
        self.game_time.reset()
        self.background.reset()
        self.states["skill_tree"].reset()


        self.world_name = world_name
        self.player_name = player_name
        self.player_class = player_class
        if player_class == "Mickeye":
            self.states["skill_tree"].get_class(MickeyeTree().skill_tree())
        elif player_class == "Dagor":
            self.states["skill_tree"].get_class(DagorTree().skill_tree())
        elif player_class == "Magician":
            self.states["skill_tree"].get_class(MagicianTree().skill_tree())
        world_seed = self.server.world_seed if self.is_host and self.server else (
            self.client.world_seed if self.is_multiplayer and self.client else seed)
        world_width = max(250, min(2000, int(size)))
        self.difficulty_level = max(0, min(5, int(difficulty)))
        self.world = World(world_seed=world_seed, width=world_width)
        player_spawn_x, player_spawn_y = self.world.get_player_spawn_point()

        initial_stats = CLASS_SETTINGS.get(self.player_class, {})
        initial_items = initial_stats.get('initial_items', {})

        self.player = Player(player_spawn_x, player_spawn_y, self.player_name, self.player_class, initial_stats)
        self.player_inventory = Inventory(self.player)
        for item_id, amount in initial_items.items():
            self.player_inventory.add_item(item_id, amount)

        self.enemies = pygame.sprite.Group()
        self.items_on_ground = pygame.sprite.Group()
        self.boss_enemy = None
        self.camera = Camera(self.player)
        self.quest_manager = QuestManager(self.player)
        self.form_system = FormSynergySystem(self.player)

        self.current_day = 1
        self.days_passed = 0
        self.current_time_of_day_hours = 6
        self.day_phase = 'day'
        self.boss_spawned = False
        self.boss_defeated = False

        if not self.is_multiplayer or self.is_host:
            self.spawn_enemies(self.difficulty_level)
            wx, wy = self.world.get_top_solid_tile_pos(self.world.width * TILE_SIZE // 2)
            self.enemies.add(Enemy(wx, wy - 64, 'vedm', self.difficulty_level))
        self.player.game = self
        self.world.enemies = self.enemies
        self.world.items_on_ground = self.items_on_ground
        if self.client:
            self.client.send_join(self.player_name, self.player_class)

        self.music_manager.play_music(MUSIC_MENU)
        self.states["playing"] = PlayingState(self)
        self.change_state(self.states["playing"])

    def load_existing_game(self, save_name):
        game_data = load_game(save_name)
        if game_data is None or game_data.player_class not in CLASS_SETTINGS:
            return False
        self.close_network()
        self.reset_game_state()
        self.game_time.reset()
        self.background.reset()
        self.states["skill_tree"].reset()

        if game_data:
            self.player_name = game_data.player_name
            self.player_class = game_data.player_class
            self.world_name = game_data.world_name

            self.campaign = Campaign(getattr(game_data, 'campaign', None))
            self.world = World(world_seed=game_data.world_seed, width=getattr(game_data, "world_width", 250))
            self.player = Player(game_data.player_x, game_data.player_y,
                                 game_data.player_name, game_data.player_class,
                                 initial_stats=CLASS_SETTINGS.get(game_data.player_class))
            self.player.current_health = game_data.player_health
            self.player.current_stamina = game_data.player_stamina
            self.player.current_mana = game_data.player_mana
            self.player.attacks_damage = getattr(game_data, 'player_attacks_damage', self.player.attacks_damage)
            self.player.coins = game_data.player_coins
            for name in ('health', 'mana', 'stamina'):
                value = getattr(game_data, 'player_max_' + name, None)
                if value:
                    setattr(self.player, 'max_' + name, value)
            for name, value in getattr(game_data, 'player_progress', {}).items():
                if name in PLAYER_SAVE_STATS:
                    setattr(self.player, name, value)

            self.player_inventory = Inventory(self.player)
            self.player_inventory.slots = [tuple(s) if s and s[0] in ITEM_DATA and s[1] > 0 else None
                                           for s in game_data.player_inventory_slots][:self.player_inventory.max_slots]
            self.player_inventory.equipped = getattr(game_data, 'equipped_item', None)

            self.enemies = pygame.sprite.Group()
            for enemy_data in game_data.enemies_data:
                if enemy_data['type'] == 'boss':
                    enemy = BossEnemy(enemy_data['x'], enemy_data['y'])
                    enemy.current_health = enemy_data['health']
                    self.boss_enemy = enemy
                else:
                    enemy = Enemy(enemy_data['x'], enemy_data['y'], enemy_data['type'], enemy_data['difficulty'])
                    enemy.max_health = enemy_data.get('max_health', enemy.max_health)
                    enemy.current_health = min(enemy.max_health, enemy_data['health'])
                    enemy.damage = enemy_data.get('damage', enemy.damage)
                    enemy.speed = enemy_data.get('speed', enemy.speed)
                self.enemies.add(enemy)

            if not self.campaign.witch_defeated and not any(e.enemy_type == 'vedm' and e.current_health > 0 for e in self.enemies):
                x, y = self.world.get_top_solid_tile_pos(self.world.width * TILE_SIZE // 2)
                self.enemies.add(Enemy(x, y - 64, 'vedm', game_data.difficulty_level))

            self.items_on_ground = pygame.sprite.Group()
            for item_data in game_data.items_on_ground_data:
                item = Item(item_data['x'], item_data['y'], item_data['item_id'])
                self.items_on_ground.add(item)

            if self.player_class == "Mickeye":
                self.states["skill_tree"].get_class(MickeyeTree().skill_tree())
            elif self.player_class == "Dagor":
                self.states["skill_tree"].get_class(DagorTree().skill_tree())
            elif self.player_class == "Magician":
                self.states["skill_tree"].get_class(MagicianTree().skill_tree())

            if game_data.objects_data:
                self.world.objects = pygame.sprite.Group()
            for obj_data in game_data.objects_data:
                if obj_data['type'] == 'tree':
                    house = Tree(obj_data['x'], obj_data['y'], obj_data["image"])
                elif obj_data["type"] == "Forge":
                    house = Forge(
                        obj_data['x'], obj_data['y'],
                        obj_data["image"],
                        obj_data['size_x'],
                        obj_data['size_y'],
                        house_type="forge"
                    )
                elif obj_data["type"] == "MageTower":
                    house = MageTower(
                        obj_data['x'], obj_data['y'],
                        obj_data["image"],
                        obj_data['size_x'],
                        obj_data['size_y'],
                        house_type="watchtower"
                    )
                elif obj_data["type"] == "CastleEntrance":
                    house = CastleEntrance(
                        obj_data['x'], obj_data['y'],
                        obj_data["image"],
                        obj_data['size_x'],
                        obj_data['size_y'],
                        house_type="castle"
                    )
                elif obj_data["type"] == "Grates":
                    house = Grates(
                        obj_data['x'], obj_data['y'],
                        obj_data["image"],
                        obj_data['size_x'],
                        obj_data['size_y'],
                        house_type="gates"
                    )
                elif obj_data["type"] in ("EnemyCastleState", "EnemyCastleEntrance"):
                    house = EnemyCastleEntrance(
                        obj_data['x'], obj_data['y'],
                        obj_data["image"],
                        obj_data['size_x'],
                        obj_data['size_y'],
                        house_type="enemy_castle"
                    )
                elif obj_data["type"] == "House":
                    house = House(obj_data['x'], obj_data['y'], obj_data["image"], obj_data["size_x"], obj_data["size_y"])
                else:
                    continue
                self.world.objects.add(house)

            for obj in game_data.objects_data:
                t = obj["type"]

                if t == "Decor":
                    decor = Decor(obj["x"], obj["y"], obj["image"])

                elif t == "SwayDecor":
                    decor = SwayDecor(obj["x"], obj["y"], obj["image"])
                    decor.angle = obj.get("angle", 0)
                    decor.angular_velocity = obj.get("angular_velocity", 0)
                    decor.tip_angle = obj.get("tip_angle", 0)
                    decor.tip_velocity = obj.get("tip_velocity", 0)
                    decor.wind_phase = obj.get("wind_phase", decor.wind_phase)
                    decor.wind_strength = obj.get("wind_strength", decor.wind_strength)

                elif t == "AnimatedDecor":
                    decor = AnimatedDecor(
                        obj["x"],
                        obj["y"],
                        obj["image"],
                        obj.get("frames", 7)
)
                elif t == "EffectDecor":
                    decor = EffectDecor(obj["x"], obj["y"], obj["image"])

                else:
                    continue

                if obj.get('surface_bounds'):
                    decor.surface_bounds = pygame.Rect(obj['surface_bounds'])
                else:
                    tx = max(0, min(self.world.width - 1, decor.rect.centerx // TILE_SIZE))
                    y = self.world.get_surface_y(tx)
                    decor.surface_bounds = pygame.Rect(tx * TILE_SIZE, y - TILE_SIZE, TILE_SIZE, TILE_SIZE)
                self.world.objects.add(decor)

            self.quest_manager = QuestManager(self.player)

            for q_data in game_data.active_quests:
                self.quest_manager.active_quests.append(Quest.from_dict(q_data))

            for q_data in game_data.completed_quests:
                self.quest_manager.completed_quests.append(Quest.from_dict(q_data))

            self.current_day = game_data.current_day
            self.days_passed = game_data.days_passed
            self.current_time_of_day_hours = game_data.current_time_of_day_hours
            self.day_phase = game_data.day_phase

            self.game_time.current_day = game_data.current_day
            self.game_time.days_passed = game_data.days_passed
            self.game_time.day_phase = game_data.day_phase
            self.game_time.current_time_of_day_hours = game_data.current_time_of_day_hours

            for npc in game_data.npc_data:
                if npc["type"] == "KingNPC":
                    king = KingNPC(npc["x"], npc["y"])
                    king.story_index = npc["story_index"]
                    king.current_quest_id = npc["current_quest_id"]
                    king.optional_given = npc["optional_given"]
                    self.world.objects.add(king)
                else:
                    pc = NPC(npc["x"], npc["y"], ["Привет, путник.", "Будь осторожен за городом."])
                    self.world.objects.add(pc)

            self.states["skill_tree"].load_tree_state(
                game_data.skill_tree_state
            )

            self.difficulty_level = game_data.difficulty_level
            self.boss_spawned = game_data.boss_spawned
            self.boss_defeated = game_data.boss_defeated

            self.player.hp_lerp = self.player.current_health
            self.player.mana_lerp = self.player.current_mana
            self.player.stamina_lerp = self.player.current_stamina
            self.player.game = self
            self.world.enemies = self.enemies
            self.world.items_on_ground = self.items_on_ground
            self.form_system = FormSynergySystem(self.player)
            self.world.ensure_chunks(self.player.rect.centerx)
            if getattr(game_data, 'generation_version', 0) < 3:
                for obj in self.world.objects:
                    tx = max(0, min(self.world.width - 1, obj.rect.centerx // TILE_SIZE))
                    ground = self.world.get_surface_y(tx)
                    obj.rect.bottom = ground
                    if hasattr(obj, 'anchor'):
                        obj.anchor = pygame.Vector2(obj.rect.midbottom)
                    if isinstance(obj, Decor):
                        obj.surface_bounds = pygame.Rect(tx * TILE_SIZE, ground - TILE_SIZE, TILE_SIZE, TILE_SIZE)
                for enemy in self.enemies:
                    enemy.rect.bottom = self.world.get_top_solid_tile_pos(enemy.rect.centerx)[1]
                self.player.rect.bottom = self.world.get_top_solid_tile_pos(self.player.rect.centerx)[1]
                self.player.pos = pygame.Vector2(self.player.rect.topleft)
            self.camera = Camera(self.player)
            self.music_manager.play_music(MUSIC_MENU)
            self.states["playing"] = PlayingState(self)
            self.change_state(self.states["playing"])
            if self.campaign.stage >= 5:
                self.change_state(self.states['ending'])
            self._saved_campaign_stage = self.campaign.stage
            return True
        else:
            print(f"Не удалось загрузить игру '{save_name}'. Возврат в главное меню.")
            self.change_state(MainMenuState(self))

    def save_current_game(self, autosave=False):
        if self.player and self.world:
            game_data = GameData()
            game_data.active_quests = [
                q.to_dict() for q in self.quest_manager.active_quests
            ]
            game_data.completed_quests = [
                q.to_dict() for q in self.quest_manager.completed_quests
            ]
            game_data.player_name = self.player.player_name
            game_data.player_class = self.player.player_class
            game_data.player_x = self.player.rect.x
            game_data.player_y = self.player.rect.y
            if self.current_state in (self.states['castle'], self.states['enemy_castle']) or (
                    self.current_state in (self.states['pause'], self.states['skill_tree'], self.states['quest_log']) and self.previous_game_state in (self.states['castle'], self.states['enemy_castle'])):
                point = getattr(self, 'last_world_pos', self.world.get_player_spawn_point())
                game_data.player_x = point[0] - self.player.rect.width // 2
                game_data.player_y = point[1] - self.player.rect.height
            game_data.campaign = self.campaign.to_dict()
            game_data.player_health = self.player.current_health
            game_data.player_stamina = self.player.current_stamina
            game_data.player_mana = self.player.current_mana
            game_data.player_max_health = self.player.max_health
            game_data.player_max_stamina = self.player.max_stamina
            game_data.player_max_mana = self.player.max_mana
            game_data.player_attacks_damage = self.player.attacks_damage
            game_data.player_coins = self.player.coins
            game_data.player_inventory_slots = self.player_inventory.slots
            game_data.player_progress = {name: getattr(self.player, name)
                                         for name in PLAYER_SAVE_STATS if hasattr(self.player, name)}
            game_data.equipped_item = self.player_inventory.equipped

            game_data.world_name = self.world_name
            game_data.world_seed = self.world.world_seed
            game_data.world_width = self.world.width

            game_data.npc_data = []

            for obj in self.world.objects:
                if isinstance(obj, NPC):
                    game_data.npc_data.append({
                        "type": obj.__class__.__name__,
                        "x": obj.rect.x,
                        "y": obj.rect.y,
                        "dialog": obj.dialog,
                        "story_index": getattr(obj, "story_index", None),
                        "current_quest_id": getattr(obj, "current_quest_id", None),
                        "optional_given": getattr(obj, "optional_given", False)
                    })
            game_data.objects_data = []
            for obj in self.world.objects:
                if isinstance(obj, Tree):
                    game_data.objects_data.append({
                        'type': 'tree',
                        'x': obj.rect.x,
                        'y': obj.rect.y,
                        'image': obj.image_path
                    })
                if isinstance(obj, House):
                    game_data.objects_data.append({
                        'type': obj.__class__.__name__,
                        'x': obj.rect.x,
                        'y': obj.rect.y,
                        'image': obj.image_path,
                        'size_x': obj.size_x,
                        'size_y': obj.size_y,

                    })
                if isinstance(obj, Grates):
                    game_data.objects_data.append({
                        'type': obj.__class__.__name__,
                        'x': obj.rect.x,
                        'y': obj.rect.y,
                        'image': obj.image_path,
                        'size_x': obj.size_x,
                        'size_y': obj.size_y,

                    })
                if isinstance(obj, Decor):
                        game_data.objects_data.append(obj.serialize())

            game_data.skill_tree_state = (
                self.states["skill_tree"].save_tree_state()
            )

            game_data.current_day = self.game_time.current_day
            game_data.days_passed = self.game_time.days_passed
            game_data.current_time_of_day_hours = self.game_time.current_time_of_day_hours
            game_data.day_phase = self.game_time.day_phase
            game_data.difficulty_level = self.difficulty_level
            game_data.boss_spawned = self.boss_spawned
            game_data.boss_defeated = self.boss_defeated

            game_data.enemies_data = []
            for enemy in self.enemies:
                enemy_data = {
                    'x': enemy.rect.x,
                    'y': enemy.rect.y,
                    'type': enemy.enemy_type,
                    'health': enemy.current_health,
                    'max_health': enemy.max_health,
                    'damage': enemy.damage,
                    'speed': enemy.speed,
                    'difficulty': enemy.difficulty_level
                }
                game_data.enemies_data.append(enemy_data)

            game_data.items_on_ground_data = []
            for item in self.items_on_ground:
                item_data = {
                    'x': item.rect.x,
                    'y': item.rect.y,
                    'item_id': item.item_id
                }
                game_data.items_on_ground_data.append(item_data)

            save_game(game_data, self.world_name + ('_autosave' if autosave else ''))
            self.save_notice = 'Автосохранение' if autosave else 'Игра сохранена'
            self.save_notice_timer = 3.0
            return True
        else:
            print("Нет активной игры для сохранения!")

    def update_game_data(self, game_data):
        if self.player:
            game_data.player_name = self.player.player_name
            game_data.player_class = self.player.player_class
            game_data.player_x = self.player.rect.x
            game_data.player_y = self.player.rect.y
            if self.current_state in (self.states['castle'], self.states['enemy_castle']) or (
                    self.current_state in (self.states['pause'], self.states['skill_tree'], self.states['quest_log']) and self.previous_game_state in (self.states['castle'], self.states['enemy_castle'])):
                point = getattr(self, 'last_world_pos', self.world.get_player_spawn_point())
                game_data.player_x = point[0] - self.player.rect.width // 2
                game_data.player_y = point[1] - self.player.rect.height
            game_data.campaign = self.campaign.to_dict()
            game_data.player_health = self.player.current_health
            game_data.player_stamina = self.player.current_stamina
            game_data.player_mana = self.player.current_mana
            game_data.player_max_health = self.player.max_health
            game_data.player_max_stamina = self.player.max_stamina
            game_data.player_max_mana = self.player.max_mana
            game_data.player_attacks_damage = self.player.attacks_damage
            game_data.player_coins = self.player.coins
            game_data.player_inventory_slots = self.player_inventory.slots

        if self.world:
            game_data.world_seed = self.world.world_seed
            game_data.world_width = self.world.width
            game_data.objects_data = []
            for obj in self.world.objects:
                if isinstance(obj, Tree):
                    game_data.objects_data.append({
                        'x': obj.rect.x,
                        'y': obj.rect.y,
                    })
            game_data.enemies_data = []
            for enemy in self.world.enemies:
                if enemy.current_health > 0:
                    game_data.enemies_data.append({
                        'x': enemy.rect.x,
                        'y': enemy.rect.y,
                        'enemy_type': enemy.enemy_type,
                        'health': enemy.current_health,
                        'difficulty_level': enemy.difficulty_level
                    })
            game_data.items_on_ground_data = []
            for item in self.world.items_on_ground:
                game_data.items_on_ground_data.append({
                    'x': item.rect.x,
                    'y': item.rect.y,
                    'item_id': item.item_id
                })

        if self.game_time:
            game_data.current_day = self.game_time.current_day
            game_data.days_passed = self.game_time.days_passed
            game_data.current_time_of_day_hours = self.game_time.current_time_of_day_hours
            game_data.day_phase = self.game_time.day_phase
            game_data.difficulty_level = self.difficulty_level
            game_data.boss_spawned = self.boss_spawned
            game_data.boss_defeated = self.boss_defeated

    def spawn_enemies(self, difficulty_level):
        if self.is_multiplayer and not self.is_host:
            return
        if len(self.enemies) >= 36:
            return
        kinds = ['goblin', 'ork', 'mag', 'gnom', 'vampir', 'oboroten']
        rng = random.Random(self.world.world_seed + self.current_day)
        candidates = [x for x in range(10, self.world.width - 10)
                      if not self.world.is_in_human_settlement(x)]
        for _ in range(min(8, 36 - len(self.enemies))):
            x = rng.choice(candidates)
            self.enemies.add(Enemy(x * TILE_SIZE, self.world.get_surface_y(x) - 64,
                                   rng.choice(kinds), min(difficulty_level, 5)))

    def spawn_boss(self):
        if not self.boss_spawned:
            spawn_x, spawn_y = self.world.get_player_spawn_point()
            spawn_x = (WORLD_WIDTH * TILE_SIZE) // 2
            if self.world.is_in_human_settlement(spawn_x):
                return
            self.boss_enemy = BossEnemy(spawn_x, spawn_y)
            self.enemies.add(self.boss_enemy)
            self.boss_spawned = True
            print("Босс появился!")
            self.music_manager.play_music(MUSIC_BOSS_BATTLE, loop=0)

    def run(self):
        while True:
            self.dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.close_network()
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    self.current_screen_width = event.w
                    self.current_screen_height = event.h
                    self.screen = pygame.display.set_mode((self.current_screen_width, self.current_screen_height),
                                                          pygame.RESIZABLE)

                    self.scale_x = self.current_screen_width / self.initial_screen_width
                    self.scale_y = self.current_screen_height / self.initial_screen_height

                    if hasattr(self.current_state, 'on_screen_resize'):
                        self.current_state.on_screen_resize(self.current_screen_width, self.current_screen_height)
                self.music_manager.handle_fade_event(event)
                self.current_state.handle_event(event)

            self.current_state.update()
            self.update_autosave(self.dt)
            if self.is_multiplayer and self.player and self.world:
                from network import update_session
                update_session(self, self.dt)

            self.screen.fill(1 if self.day_phase == 'day' else 1)
            if self.world and self.current_day > self.spawn_day:
                self.spawn_day = self.current_day
                self.spawn_enemies(self.current_day)

            self.display_surface.fill(1 if self.day_phase == 'day' else 1)
            self.current_state.draw(self.display_surface)
            if self.save_notice_timer > 0:
                notice = self.inventory_font.render(self.save_notice, True, (230, 215, 164))
                self.display_surface.blit(notice, (20, self.initial_screen_height - 30))

            scaled_surface = pygame.transform.scale(self.display_surface, (self.current_screen_width, self.current_screen_height))
            self.screen.blit(scaled_surface, (0, 0))

            pygame.display.flip()

    def update_autosave(self, dt):
        self.save_notice_timer = max(0, self.save_notice_timer - dt)
        if not self.player or not self.world or self.player.current_health <= 0:
            return
        if self.is_multiplayer and not self.is_host:
            return
        if self.current_state not in (self.states['playing'], self.states['castle']):
            return
        self.autosave_timer += dt
        if self.autosave_timer >= 60 or self.campaign.stage != self._saved_campaign_stage:
            try:
                self.save_current_game(autosave=True)
                self._saved_campaign_stage = self.campaign.stage
                self.autosave_timer = 0
            except OSError:
                self.save_notice = 'Не удалось сохранить игру'
                self.save_notice_timer = 4
                self.autosave_timer = 45

    def close_network(self):
        if self.client:
            self.client.close()
        if self.server:
            self.server.close()
        self.client = self.server = None
        self.is_multiplayer = self.is_host = False

    def restore_world_position(self):
        p = self.player
        point = getattr(self, 'last_world_pos', self.world.get_player_spawn_point())
        self.world.ensure_chunks(point[0])
        p.rect.midbottom = point
        p.pos = pygame.Vector2(p.rect.topleft)
        p.vel_x = p.vel_y = 0
        p.on_ground = True
        self.camera.update()

    def draw_bar(self, surface, x, y, current_value, max_value, color, label=None, width=BAR_WIDTH, height=BAR_HEIGHT):
        if max_value <= 0:
            percentage = 0
        else:
            percentage = current_value / max_value

        bar_outline_rect = pygame.Rect(x, y, width, height)
        bar_fill_rect = pygame.Rect(x, y, width * percentage, height)

        pygame.draw.rect(surface, color, bar_fill_rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, bar_outline_rect, 2, border_radius=4)

        if label:
            text_surface = self.hud_font.render(label, True, WHITE)
            text_rect = text_surface.get_rect(center=(x + width // 2, y + height // 2))
            surface.blit(text_surface, text_rect)

    def hud_shake(self, player):
        t = pygame.time.get_ticks() - player.last_damage_time
        if t < 200:
            return random.randint(-3, 3), random.randint(-3, 3)
        return 0, 0


    def draw_dark_bar(
            self,
            surface,
            x, y,
            width, height,
            current, max_value,
            lerp_value,
            color_main,
            color_dark,
            loss_color,
            label,
            font,
            player
    ):
        pct = max(0, min(1, current / max_value))
        lerp_pct = max(0, min(1, lerp_value / max_value))

        shake_x, shake_y = self.hud_shake(player)
        x += shake_x
        y += shake_y

        bg = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (10, 10, 15), bg,)

        loss_w = int(width * lerp_pct)
        pygame.draw.rect(
            surface,
            loss_color,
            (x, y, loss_w, height),
            border_radius=8
        )

        fill_w = int(width * pct)
        for i in range(fill_w):
            t = i / width
            r = int(color_dark[0] + (color_main[0] - color_dark[0]) * t)
            g = int(color_dark[1] + (color_main[1] - color_dark[1]) * t)
            b = int(color_dark[2] + (color_main[2] - color_dark[2]) * t)
            pygame.draw.line(surface, (r, g, b), (x + i, y), (x + i, y + height))



        txt = font.render(f"{tr(label)}  {int(current)}/{int(max_value)}", True, TEXT_COLOR)
        surface.blit(txt, (x + 12, y + height // 2 - txt.get_height() // 2))


    def draw_hud(self, surface):

        self.player.update_resource_lerp(self.dt)

        self.draw_dark_bar(
            surface,
            30, 30,
            320, 28,
            self.player.current_health,
            self.player.max_health,
            self.player.hp_lerp,
            HP_MAIN, HP_DARK, HP_LOSS,
            "HP",
            self.hud_font,
            self.player
        )

        self.draw_dark_bar(
            surface, 30, 30, 320, 26,
            self.player.current_health, self.player.max_health,
            self.player.hp_lerp,
            HP_MAIN, HP_DARK, HP_LOSS,
            "HP", self.hud_font, self.player
        )

        self.draw_dark_bar(
            surface, 30, 70, 320, 26,
            self.player.current_stamina, self.player.max_stamina,
            self.player.stamina_lerp,
            ST_MAIN, ST_DARK, ST_MAIN,
            "ST", self.hud_font, self.player
        )

        self.draw_dark_bar(
            surface, 30, 110, 320, 26,
            self.player.current_mana, self.player.max_mana,
            self.player.mana_lerp,
            MP_MAIN, MP_DARK, MP_MAIN,
            "MN", self.hud_font, self.player
        )

        coins_text = self.hud_font.render(f"Монеты: {self.player.coins}", True, UI_TEXT_COLOR)
        surface.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - BAR_MARGIN, BAR_MARGIN))

        day = self.game_time.current_day
        self.current_day = self.game_time.current_day
        hour = int(self.game_time.current_time_of_day_hours)
        minute = int((self.game_time.current_time_of_day_hours % 1) * 60)
        phase = self.game_time.day_phase
        self.day_phase = self.game_time.day_phase

        day_text = self.hud_font.render(f"День: {day}", True, UI_TEXT_COLOR)
        surface.blit(day_text, (SCREEN_WIDTH - day_text.get_width() - BAR_MARGIN, BAR_MARGIN + 30))

        time_text = self.hud_font.render(f"Время: {hour:02d}:{00:02d} ({phase})", True, UI_TEXT_COLOR)
        surface.blit(time_text, (SCREEN_WIDTH - time_text.get_width() - BAR_MARGIN, BAR_MARGIN + 60))

        if self.boss_enemy and self.boss_enemy.current_health > 0:
            boss_bar_x = SCREEN_WIDTH // 2 - BAR_WIDTH // 2
            boss_bar_y = BAR_MARGIN * 2 + BAR_HEIGHT * 3 + 20
            self.draw_bar(surface, boss_bar_x, boss_bar_y,
                          self.boss_enemy.current_health, self.boss_enemy.max_health, RED, "БОСС")


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        from release_smoke import run
        report = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
        sys.exit(run(Game, report))
    Game().run()
