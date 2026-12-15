import pickle
import os
import re
import struct


class _LegacyDtype:
    """Decode scalar values written by old builds without importing NumPy."""
    def __init__(self, code, *args):
        self.code, self.byteorder = code, '<'

    def __setstate__(self, state):
        self.byteorder = state[1]


def _legacy_scalar(dtype, value):
    kind = dtype.code.lstrip('<>=|')[0]
    byteorder = 'big' if dtype.byteorder == '>' else 'little'
    if kind in ('i', 'u', 'b'):
        return int.from_bytes(value, byteorder, signed=kind == 'i')
    if kind == 'f' and len(value) in (4, 8):
        return struct.unpack(('>' if byteorder == 'big' else '<') + ('f' if len(value) == 4 else 'd'), value)[0]
    raise pickle.UnpicklingError('Unsupported legacy scalar type')


class _SaveUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module == 'numpy' and name == 'dtype':
            return _LegacyDtype
        if module in ('numpy.core.multiarray', 'numpy._core.multiarray') and name == 'scalar':
            return _legacy_scalar
        return super().find_class(module, name)
from settings import SAVE_FILE_PATH
class GameData:
    def __init__(self):
        self.player_name = ""
        self.player_class = ""
        self.player_x = 0
        self.player_y = 0
        self.player_health = 0
        self.player_stamina = 0
        self.player_mana = 0
        self.player_max_health = 0
        self.player_max_stamina = 0
        self.player_max_mana = 0
        self.player_attack_damage = 0
        self.player_coins = 0
        self.player_inventory_slots = []

        self.world_name = ""
        self.world_seed = 0
        self.objects_data = []

        self.current_day = 0
        self.days_passed = 0
        self.current_time_of_day_hours = 0
        self.day_phase = 'day'
        self.difficulty_level = 0
        self.boss_spawned = False
        self.boss_defeated = False
        self.campaign = None
        self.generation_version = 3

        self.player_stats = []

        self.npc_data = []

        self.active_quests = []
        self.completed_quests = []

        self.skill_tree_state = {}

        self.skill_tree_data = {}
        self.unlocked_forms = []

        self.king_story_index = 0
        self.king_current_quest_id = None

        self.current_game_state = "playing"

        self.enemies_data = []
        self.items_on_ground_data = []


def _save_path(save_name):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', str(save_name)).strip(' .')[:100] or 'world'
    return os.path.join(SAVE_FILE_PATH, name + '.sav')


def save_game(game_data, save_name="default_save"):
    if not os.path.exists(SAVE_FILE_PATH):
        os.makedirs(SAVE_FILE_PATH)
    file_path = _save_path(save_name)
    temporary_path = file_path + '.tmp'
    with open(temporary_path, 'wb') as f:
        pickle.dump(game_data, f)
    os.replace(temporary_path, file_path)
    print(f"Игра успешно сохранена в {file_path}")


def load_game(save_name="default_save"):
    file_path = _save_path(save_name)
    if not os.path.exists(file_path):
        print(f"Файл сохранения не найден по пути: {file_path}")
        return None
    try:
        with open(file_path, 'rb') as f:
            game_data = _SaveUnpickler(f).load()
        if not isinstance(game_data, GameData):
            raise ValueError('Unrecognized save format')
        defaults = GameData()
        for key, value in vars(defaults).items():
            if not hasattr(game_data, key):
                setattr(game_data, key, 0 if key == 'generation_version' else value)
        return game_data
    except Exception as e:
        print(f"Ошибка при загрузке игры: {e}")
        return None

def list_save_files():
    saves = []
    if os.path.exists(SAVE_FILE_PATH):
        for filename in os.listdir(SAVE_FILE_PATH):
            if filename.endswith(".sav"):
                saves.append(filename[:-4])
    return sorted(saves)

def has_save_file():
    return bool(list_save_files())


def delete_save(save_name):
    """Delete one selected save; callers confirm the choice in the game UI."""
    try:
        os.remove(_save_path(save_name))
        return True
    except FileNotFoundError:
        return False
