# settings.py

# Размеры экрана
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
TILE_SIZE = 64
FPS = 60

# Цвета (в формате RGB)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (170, 170, 170)
DARK_GRAY = (50, 50, 50)
LIGHT_BLUE = (173, 216, 230)
BROWN = (139, 69, 19)
WATER_BLUE = (0, 100, 200, 150)
DARK_GREEN = (0, 128, 0)
STONE_GRAY = (112, 128, 144)
SNOW_WHITE = (230, 240, 250)
UI_TEXT_COLOR = (50, 50, 50)
UI_HEALTH_COLOR = (200, 50, 50)
UI_STAMINA_COLOR = (50, 200, 50)
UI_MANA_COLOR = (50, 50, 200)
UI_BG_COLOR = (50, 50, 50, 150)

# Шрифты
FONT_PATH = "assets/fonts/PressStart2P-Regular.ttf"
MENU_FONT_SIZE = 60
BUTTON_FONT_SIZE = 40
FONT_SIZE = 30

# Настройки игрока
PLAYER_SPEED = 5
PLAYER_JUMP_STRENGTH = 15
GRAVITY = 0.8
PLAYER_PICKUP_RADIUS = TILE_SIZE * 1.5
PLAYER_ATTACK_DURATION = 15
PLAYER_ATTACK_COOLDOWN = 15
PLAYER_JUMP_STAMINA_COST = 10
PLAYER_HURT_DURATION = 30
PLAYER_STAMINA_REGEN = 0.5
PLAYER_MANA_REGEN = 0.2
PLAYER_HEALTH_REGEN = 0.1
PLAYER_SPRITE_SCALE = 1.5
PLAYER_DEFENSE_DOURATION = 1000
PLAYER_DEFENSE_COLDOWN = 0
PLAYER_SIZE = (63 , 63)


##############
# ДЕКОР
##############

# МИР И ДЕРЕВНЯ
WORLD_FOLDER = 'assets/images/objects/decorat/world'

# ЭФФЕКТЫ
PILL1_IMAGE = f"{WORLD_FOLDER}/pill1.png"
PILL2_IMAGE = f"{WORLD_FOLDER}/pill2.png"

EFFECT_ROCK_IMAGE = f"{WORLD_FOLDER}/efect_rock.png"

# ШОТАЮТЬСЯ
DECOR_STATIC = "static"
DECOR_SWAY = "sway"
DECOR_ANIMATED = "animated"
DECOR_EFFECT = "effect"


STALK_IMAGE = f"{WORLD_FOLDER}/light/stolv.png"
UP_STALK_IMAGE = f"{WORLD_FOLDER}/light/stolk.png"
LIGHT_IMAGE = f"{WORLD_FOLDER}/light/light.png"
OFF_LIGHT_IMAGE = f"{WORLD_FOLDER}/light/darklight.png"

GRASS1_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass1.png"
GRASS2_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass2.png"
GRASS3_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass3.png"
GRASS4_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass4.png"
GRASS5_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass5.png"
GRASS6_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass6.png"
GRASS7_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass7.png"
GRASS8_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass8.png"
GRASS9_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grass9.png"

GRASSES1_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grasses1.png"
GRASSES2_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grasses2.png"
GRASSES3_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/grasses3.png"

SUNGRASS1_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/sungrass1.png"
SUNGRASS2_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/sungrass2.png"
SUNGRASS3_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/sungrass3.png"

SENO1_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/seno1.png"
SENO2_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/seno2.png"
SENO3_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/seno3.png"
SENO4_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/seno4.png"
SENO5_DETAIL_IMAGE = f"{WORLD_FOLDER}/grass/seno5.png"


# ОБЫЧНЫЕ

CAR_IMAGE = f"{WORLD_FOLDER}/car/car.png"
WHEEL_IMAGE = f"{WORLD_FOLDER}/car/wheel.png"

ROSE_IMAGE = f"{WORLD_FOLDER}/state/rose.png"
STATE_IMAGE = f"{WORLD_FOLDER}/state/state.png"

MAGIC_ROCK_IMAGE = f"{WORLD_FOLDER}/magicrock.png"

ROCK1_IMAGE = f"{WORLD_FOLDER}/rock1.png"
ROCK2_IMAGE = f"{WORLD_FOLDER}/rock2.png"
ROCK3_IMAGE = f"{WORLD_FOLDER}/rock3.png"

ROCKS_IMAGE = f"{WORLD_FOLDER}/rocky.png"

TICWA1_IMAGE = f"{WORLD_FOLDER}/ticwa1.png"
TICWA2_IMAGE = f"{WORLD_FOLDER}/ticwa2.png"

VASE1_IMAGE = f"{WORLD_FOLDER}/vase1.png"
VASE2_IMAGE = f"{WORLD_FOLDER}/vase2.png"
VASE3_IMAGE = f"{WORLD_FOLDER}/vase3.png"

WOOD_IMAGE = f"{WORLD_FOLDER}/wood.png"
WOODS_IMAGE = f"{WORLD_FOLDER}/woods.png"

WOODEND_IMAGE = f"{WORLD_FOLDER}/woodend.png"




# ДЕРЕВНЯ
VILLAGE_FOLDER = 'assets/images/objects/decorat/village'

# ТАЙТЛЫ ДЛЯ АНИМАЦИИ

CHES_WOOD_IMAGE = f"{VILLAGE_FOLDER}/chesh/chesh_wood.png"
CHES_ROCK_IMAGE = f"{VILLAGE_FOLDER}/chesh/chesh_rock.png"
CHES_IRON_IMAGE = f"{VILLAGE_FOLDER}/chesh/chesh_iron.png"
CHES_GOLD_IMAGE = f"{VILLAGE_FOLDER}/chesh/chesh_gold.png"

# ШОТАЮТЬСЯ

CLOTH1_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth1.png"
CLOTH2_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth2.png"
CLOTH3_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth3.png"
CLOTH4_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth4.png"
CLOTH5_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth5.png"
CLOTH6_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth6.png"
CLOTH7_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth7.png"
CLOTH8_IMAGE = f"{VILLAGE_FOLDER}/dryer/cloth8.png"
STOLBIC1_IMAGE = f"{VILLAGE_FOLDER}/dryer/stolb1.png"
STOLBIC2_IMAGE = f"{VILLAGE_FOLDER}/dryer/stolb2.png"
WEREVKA1_IMAGE = f"{VILLAGE_FOLDER}/dryer/werevka1.png"
WEREVKA2_IMAGE = f"{VILLAGE_FOLDER}/dryer/werevka2.png"

BATTLE_PUGALO_IMAGE = f"{VILLAGE_FOLDER}/pegalos/batle.png"
PUGALO_IMAGE = f"{VILLAGE_FOLDER}/pegalos/pygalo.png"

STOLB_IMAGE = f"{VILLAGE_FOLDER}/flage/stolb.png"
FLAG_IMAGE = f"{VILLAGE_FOLDER}/flage/flag.png"

LIFT1_IMAGE = f"{VILLAGE_FOLDER}/lift/lift1.png"
LIFT2_IMAGE = f"{VILLAGE_FOLDER}/lift/lift2.png"
LIFT3_IMAGE = f"{VILLAGE_FOLDER}/lift/lift3.png"

# ОБЫЧНЫЕ

TABLE_IMAGE = f"{VILLAGE_FOLDER}/table/table.png"
CHAIRS_IMAGE = f"{VILLAGE_FOLDER}/table/tablet.png"
FOOD1_IMAGE = f"{VILLAGE_FOLDER}/table/food1.png"
FOOD2_IMAGE = f"{VILLAGE_FOLDER}/table/food2.png"
FOOD3_IMAGE = f"{VILLAGE_FOLDER}/table/food3.png"
FOOD4_IMAGE = f"{VILLAGE_FOLDER}/table/food4.png"
TOOL1_IMAGE = f"{VILLAGE_FOLDER}/table/tool1.png"
TOOL2_IMAGE = f"{VILLAGE_FOLDER}/table/tool2.png"
TOOL3_IMAGE = f"{VILLAGE_FOLDER}/table/tool3.png"
TOOL4_IMAGE = f"{VILLAGE_FOLDER}/table/tool4.png"
TOOL5_IMAGE = f"{VILLAGE_FOLDER}/table/tool5.png"
TOOL6_IMAGE = f"{VILLAGE_FOLDER}/table/tool6.png"

SWORD1_IMAGE = f"{VILLAGE_FOLDER}/tools/sword1.png"
SWORD2_IMAGE = f"{VILLAGE_FOLDER}/tools/sword2.png"
SWORD3_IMAGE = f"{VILLAGE_FOLDER}/tools/sword3.png"
SWORD4_IMAGE = f"{VILLAGE_FOLDER}/tools/sword4.png"
SWORD5_IMAGE = f"{VILLAGE_FOLDER}/tools/sword5.png"
SWORD6_IMAGE = f"{VILLAGE_FOLDER}/tools/sword6.png"

SIGN_BOARD_IMAGE = f"{VILLAGE_FOLDER}/tablo/sing.png"
PAPER1_IMAGE = f"{VILLAGE_FOLDER}/tablo/paper1.png"
PAPER2_IMAGE = f"{VILLAGE_FOLDER}/tablo/paper2.png"
PAPER3_IMAGE = f"{VILLAGE_FOLDER}/tablo/paper3.png"
PAPER4_IMAGE = f"{VILLAGE_FOLDER}/tablo/paper4.png"

SIGN1_IMAGE = f"{VILLAGE_FOLDER}/sing/sing1.png"
SIGN2_IMAGE = f"{VILLAGE_FOLDER}/sing/sing2.png"
SIGN3_IMAGE = f"{VILLAGE_FOLDER}/sing/sing3.png"
TEXT1_IMAGE = f"{VILLAGE_FOLDER}/sing/text1.png"
TEXT2_IMAGE = f"{VILLAGE_FOLDER}/sing/text2.png"

APPLE1_IMAGE = f"{VILLAGE_FOLDER}/market/apple1.png"
APPLE2_IMAGE = f"{VILLAGE_FOLDER}/market/apple2.png"
APPLE3_IMAGE = f"{VILLAGE_FOLDER}/market/apple3.png"
APPLE4_IMAGE = f"{VILLAGE_FOLDER}/market/apple4.png"
MARKET_IMAGE = f"{VILLAGE_FOLDER}/market/market.png"
ROOF_IMAGE = f"{VILLAGE_FOLDER}/market/roof.png"
STILK_IMAGE = f"{VILLAGE_FOLDER}/market/stilck.png"

BOX1_IMAGE = f"{VILLAGE_FOLDER}/box1.png"
BOX2_IMAGE = f"{VILLAGE_FOLDER}/box2.png"
BOX3_IMAGE = f"{VILLAGE_FOLDER}/box3.png"

BUCKET_IMAGE = f"{VILLAGE_FOLDER}/bucket.png"

MAGILE1_IMAGE = f"{VILLAGE_FOLDER}/deadplit.png"
MAGILE2_IMAGE = f"{VILLAGE_FOLDER}/deadplit1.png"
MAGILE3_IMAGE = f"{VILLAGE_FOLDER}/magile2.png"
MAGILE4_IMAGE = f"{VILLAGE_FOLDER}/magile3.png"

FAIR_IMAGE = f"{VILLAGE_FOLDER}/fair.png"

FENCE_IMAGE = f"{VILLAGE_FOLDER}/fence.png"

FORGE_IMAGE = f"{VILLAGE_FOLDER}/forge.png"

KAZAN_IMAGE = f"{VILLAGE_FOLDER}/kazan.png"

KILL_FLOOR_IMAGE = f"{VILLAGE_FOLDER}/kill.png"

KILL_BALL_IMAGE = f"{VILLAGE_FOLDER}/killball.png"

KILL_FENCE_IMAGE = f"{VILLAGE_FOLDER}/killfence.png"

LIGHT_FACKEL_IMAGE = f"{VILLAGE_FOLDER}/light.png"

MAL_IMAGE = f"{VILLAGE_FOLDER}/mal.png"

MESHOCK1_IMAGE = f"{VILLAGE_FOLDER}/meshoc1.png"
MESHOCK2_IMAGE = f"{VILLAGE_FOLDER}/meshoc2.png"

SENO1_IMAGE = f"{VILLAGE_FOLDER}/seno1.png"
SENO2_IMAGE = f"{VILLAGE_FOLDER}/seno2.png"

SKAMEIKA_IMAGE = f"{VILLAGE_FOLDER}/skameika.png"

STAIR_IMAGE = f"{VILLAGE_FOLDER}/stair.png"

WATER_DOWN_IMAGE = f"{VILLAGE_FOLDER}/water.png"



DECOR_REGISTRY = {
    "world": {
        "static": {
            "rock":[ROCK1_IMAGE, ROCK2_IMAGE, ROCK3_IMAGE],
            "all": [
            WOOD_IMAGE, WOODS_IMAGE,
            MAGIC_ROCK_IMAGE, CAR_IMAGE, WHEEL_IMAGE, ROSE_IMAGE, STATE_IMAGE,
            ROCKS_IMAGE, TICWA1_IMAGE, TICWA2_IMAGE, VASE1_IMAGE,
            VASE2_IMAGE, VASE3_IMAGE, WOODEND_IMAGE
            ]
        },

        "sway": {
            "grass": [
                GRASS1_DETAIL_IMAGE, GRASS2_DETAIL_IMAGE, GRASS3_DETAIL_IMAGE,
                GRASS4_DETAIL_IMAGE, GRASS5_DETAIL_IMAGE, GRASS6_DETAIL_IMAGE,
                GRASS7_DETAIL_IMAGE, GRASS8_DETAIL_IMAGE, GRASS9_DETAIL_IMAGE,
            ],
            "grasses": [
                GRASSES1_DETAIL_IMAGE, GRASSES2_DETAIL_IMAGE, GRASSES3_DETAIL_IMAGE
            ],
            "sungrass": [
                SUNGRASS1_DETAIL_IMAGE, SUNGRASS2_DETAIL_IMAGE, SUNGRASS3_DETAIL_IMAGE
            ],
            "seno": [
                SENO1_DETAIL_IMAGE, SENO2_DETAIL_IMAGE,
                SENO3_DETAIL_IMAGE, SENO4_DETAIL_IMAGE, SENO5_DETAIL_IMAGE
            ],
            "light": [
                STALK_IMAGE, UP_STALK_IMAGE,  LIGHT_IMAGE, OFF_LIGHT_IMAGE
            ],


        },

        "animated": [
            CHES_WOOD_IMAGE,
            CHES_ROCK_IMAGE,
            CHES_IRON_IMAGE,
            CHES_GOLD_IMAGE,
        ],

        "effect": [
            PILL1_IMAGE,
            PILL2_IMAGE,
            EFFECT_ROCK_IMAGE,
        ]
    },

    "village": {
        "static": {
            "rock":[ROCK1_IMAGE, ROCK2_IMAGE, ROCK3_IMAGE],
            "all": [
            TABLE_IMAGE, CHAIRS_IMAGE,
            BOX1_IMAGE, BOX2_IMAGE, BOX3_IMAGE,
            BUCKET_IMAGE, SKAMEIKA_IMAGE,
            FENCE_IMAGE, TICWA1_IMAGE,
            TICWA2_IMAGE, FOOD1_IMAGE,
FOOD2_IMAGE ,
FOOD3_IMAGE ,
FOOD4_IMAGE ,
TOOL1_IMAGE ,
TOOL2_IMAGE ,
TOOL3_IMAGE ,
TOOL4_IMAGE ,
TOOL5_IMAGE ,
TOOL6_IMAGE ,

SWORD1_IMAGE,
SWORD2_IMAGE ,
SWORD3_IMAGE,
SWORD4_IMAGE ,
SWORD5_IMAGE ,
SWORD6_IMAGE ,

SIGN_BOARD_IMAGE ,
PAPER1_IMAGE ,
PAPER2_IMAGE,
PAPER3_IMAGE ,
PAPER4_IMAGE ,

SIGN1_IMAGE,
SIGN2_IMAGE ,
SIGN3_IMAGE ,
TEXT1_IMAGE ,
TEXT2_IMAGE ,

APPLE1_IMAGE ,
APPLE2_IMAGE,
APPLE3_IMAGE,
APPLE4_IMAGE ,
MARKET_IMAGE ,
ROOF_IMAGE ,
STILK_IMAGE ,

MAGILE1_IMAGE ,
MAGILE2_IMAGE ,
MAGILE3_IMAGE ,
MAGILE4_IMAGE ,

FAIR_IMAGE ,

FORGE_IMAGE ,

KAZAN_IMAGE ,

KILL_FLOOR_IMAGE ,

KILL_BALL_IMAGE ,

KILL_FENCE_IMAGE ,

LIGHT_FACKEL_IMAGE,

MAL_IMAGE ,

MESHOCK1_IMAGE ,
MESHOCK2_IMAGE ,

SENO1_IMAGE ,
SENO2_IMAGE ,

STAIR_IMAGE ,

WATER_DOWN_IMAGE
            ]
        },

        "sway": {
            "dryer": [
                CLOTH1_IMAGE, CLOTH2_IMAGE, CLOTH3_IMAGE,
                CLOTH4_IMAGE, CLOTH5_IMAGE, CLOTH6_IMAGE,
                CLOTH7_IMAGE, CLOTH8_IMAGE,
                WEREVKA1_IMAGE, WEREVKA2_IMAGE, STOLBIC1_IMAGE,
                STOLBIC2_IMAGE
            ],
            "flag": [
                FLAG_IMAGE, STOLB_IMAGE
            ],
            "pugalo": [
                BATTLE_PUGALO_IMAGE, PUGALO_IMAGE
            ],
            "lift": [
                LIFT1_IMAGE, LIFT2_IMAGE, LIFT3_IMAGE
            ],
            "grass": [
                GRASS1_DETAIL_IMAGE, GRASS2_DETAIL_IMAGE, GRASS3_DETAIL_IMAGE,
                GRASS4_DETAIL_IMAGE, GRASS5_DETAIL_IMAGE, GRASS6_DETAIL_IMAGE,
                GRASS7_DETAIL_IMAGE, GRASS8_DETAIL_IMAGE, GRASS9_DETAIL_IMAGE,
            ],
            "grasses": [
                GRASSES1_DETAIL_IMAGE, GRASSES2_DETAIL_IMAGE, GRASSES3_DETAIL_IMAGE
            ],
            "sungrass": [
                SUNGRASS1_DETAIL_IMAGE, SUNGRASS2_DETAIL_IMAGE, SUNGRASS3_DETAIL_IMAGE
            ],
            "seno": [
                SENO1_DETAIL_IMAGE, SENO2_DETAIL_IMAGE,
                SENO3_DETAIL_IMAGE, SENO4_DETAIL_IMAGE, SENO5_DETAIL_IMAGE
            ],
            "light": [
                STALK_IMAGE, UP_STALK_IMAGE, LIGHT_IMAGE, OFF_LIGHT_IMAGE
            ],
        },

        "animated": [
            LIFT3_IMAGE
        ],
    }
}





##############
# ДЕКОР
##############

# Изображения игрока
PLAYER_IDLE_IMAGE = 'idle.png'
PLAYER_RUN_IMAGE = 'run.png'
PLAYER_WALK_IMAGE = 'walk.png'
PLAYER_JUMP_IMAGE = 'jump.png'
PLAYER_ATTACK1_IMAGE = 'attack1.png'
PLAYER_ATTACK2_IMAGE = 'attack2.png'
PLAYER_ATTACK3_IMAGE = 'attack3.png'
PLAYER_DEATH_IMAGE = 'death.png'
PLAYER_DEFEND_IMAGE = 'defend.png'
PLAYER_HURT_IMAGE = 'hurt.png'

# Изображения тайлов мира
GRASS_TILE_IMAGE =  'assets/images/tiles/grass/grass2.png'
GROUND_TILE_IMAGE = 'assets/images/tiles/grass/grass5.png'
CAVE_TILE_IMAGE =  'assets/images/tiles/grass_cave.png'

SAND_GRASS_IMAGE =  'assets/images/tiles/sand.png'
SAND_GROUND_IMAGE =  'assets/images/tiles/sand_ground.png'
SAND_CAVE_IMAGE =  'assets/images/tiles/sand_cave.png'

SNOW_GRASS_IMAGE =  'assets/images/tiles/snow.png'
SNOW_GROUND_IMAGE =  'assets/images/tiles/snow_ground.png'
SNOW_CAVE_IMAGE =  'assets/images/tiles/snow_cave.png'

MOUNTAIN_GRASS_IMAGE = 'assets/images/tiles/mountain.png'
MOUNTAIN_GROUND_IMAGE = 'assets/images/tiles/mountain_ground.png'
MOUNTAIN_CAVE_IMAGE =  'assets/images/tiles/mountain_cave.png'

WATER_GRASS_IMAGE =  'assets/images/tiles/water.png'
WATER_GROUND_IMAGE =  'assets/images/tiles/water_ground.png'

# Изображения объектов мира
TREE_IMAGE = 'assets/images/objects/tree.png'
SNOW_TREE_IMAGE = 'assets/images/objects/snow_tree.png'
SAND_TREE_IMAGE = 'assets/images/objects/sand_tree.png'

# Изображения врагов
GOBLIN_IDLE_IMAGE = 'assets/images/enemies/goblin_run.png'
GOBLIN_RUN_IMAGE = 'assets/images/enemies/goblin_run.png'
NIGHT_GOBLIN_IDLE_IMAGE = 'assets/images/enemies/night_goblin_run.png'
NIGHT_GOBLIN_RUN_IMAGE = 'assets/images/enemies/night_goblin_run.png'
ORK_IDLE_IMAGE = 'assets/images/enemies/ork_run.png'
DVARF_IDLE_IMAGE = 'assets/images/enemies/dvarf_run.png'
ELF_IDLE_IMAGE = 'assets/images/enemies/elf_run.png'
VEDM_IDLE_IMAGE = 'assets/images/enemies/vedm_run.png'
MAG_IDLE_IMAGE = 'assets/images/enemies/mag_run.png'
GNOM_IDLE_IMAGE = 'assets/images/enemies/gnom_run.png'
VAMPIR_IDLE_IMAGE = 'assets/images/enemies/vampir_run.png'
OBOROTEN_IDLE_IMAGE = 'assets/images/enemies/oboroten_run.png'

# Изображения босса
BOSS_IDLE_IMAGE = 'assets/images/boss/boss_idle.png'
BOSS_ATTACK_IMAGE = 'assets/images/boss/boss_attack.png'
BOSS_DEATH_IMAGE = 'assets/images/boss/boss_death.png'



# Солнца
SUN_IMAGE = 'assets/images/backgrounds/sun/sun.png'

# Луны
CLASSIC_MOON_IMAGE = 'assets/images/backgrounds/moon/classic_moon.png'
COLD_MOON_IMAGE = 'assets/images/backgrounds/moon/cold_moon.png'
HOT_MOON_IMAGE = 'assets/images/backgrounds/moon/hot_moon.png'
BLOOD_MOON_IMAGE = 'assets/images/backgrounds/moon/blood_moon.png'

# Облака
DAY_CLOUD_FOLDER = 'assets/images/backgrounds/cloud/day'
DAY_CLOUD_QUANTITY = 14
DAWN_CLOUD_FOLDER = 'assets/images/backgrounds/cloud/dawn'
DAWN_CLOUD_QUANTITY = 4
DUST_CLOUD_FOLDER = 'assets/images/backgrounds/cloud/dusk'
DUST_CLOUD_QUANTITY = 5

# Детали
CLASSIC_DETAIL_FOLDER = 'assets/images/backgrounds/detail/classic'
CLASSIC_DETAIL_QUANTITY = 18
COLD_DETAIL_FOLDER = 'assets/images/backgrounds/detail/cold'
COLD_DETAIL_QUANTITY = 18
HOT_DETAIL_FOLDER = 'assets/images/backgrounds/detail/hot'
HOT_DETAIL_QUANTITY = 2
NIGHT_DETAIL_FOLDER = 'assets/images/backgrounds/detail/night'
NIGHT_DETAIL_QUANTITY = 1

# Фоновые изображения
CLASSIC_BACKGROUND_FOLDER = 'assets/images/backgrounds/background/classic'
CLASSIC_BACKGROUND_QUANTITY = 5
COLD_BACKGROUND_FOLDER = 'assets/images/backgrounds/background/cold'
COLD_BACKGROUND_QUANTITY = 7
HOT_BACKGROUND_FOLDER = 'assets/images/backgrounds/background/hot'
HOT_BACKGROUND_QUANTITY = 1
NIGHT_BACKGROUND_FOLDER = 'assets/images/backgrounds/background/night'
NIGHT_BACKGROUND_QUANTITY = 5
MENU_BACKGROUND_IMAGE = 'assets/images/backgrounds/old/menu_background.png'
KINDOM_BACKGROUND_IMAGE = 'assets/images/backgrounds/old/kigdom_back.png'

# Погода
BIOME_WEATHER = {
    "classic": ["rain"],
    "cold": ["snow"],
    "hot": ["sandstorm"]
}

# Шрифты
FONT_PATH = 'assets/fonts/PixeloidSans-Bold.ttf'
COIN_FONT_SIZE = 24
INVENTORY_FONT_SIZE = 18
MENU_FONT_SIZE = 48
BUTTON_FONT_SIZE = 32
UI_FONT_SIZE = 10

# Настройки анимации
ANIMATION_SPEED = 0.35

# Настройки Hab
SKILL_COLORS = {
    "neutral":  (200, 200, 220),
    "defence":  (120, 160, 220),
    "agility":  (160, 220, 160),
    "form":     (200, 0, 0),
    "ultimate": (255, 180, 90),
}

HP_MAIN = (120, 20, 20)
HP_DARK = (50, 10, 10)
HP_LOSS = (180, 40, 40)

ST_MAIN = (40, 120, 60)
ST_DARK = (20, 50, 30)

MP_MAIN = (50, 70, 140)
MP_DARK = (20, 30, 70)

METAL_DARK = (40, 40, 45)
TEXT_COLOR = (210, 210, 210)

QUEST_IMAGE = "assets/images/textures/tree.png"
TREE_ATTACK_IMAGE = "assets/images/textures/quest.png"
BACKPACK_IMAGE = "assets/images/textures/backpack.png"

# Эффекты
EFFECTS_ATTACK_IMAGE = "assets/images/effects/attack1.png"
EFFECTS_ATTACK_FRAMES = 5

EFFECTS_ARROW_IMAGE = "assets/images/effects/arrow1.png"
EFFECTS_ARROW_FRAMES = 7

EFFECTS_ROCK_IMAGE = "assets/images/effects/rock1.png"
EFFECTS_ROCK_FRAMES = 7

EFFECTS_DISBAFF_IMAGE = "assets/images/effects/-.png"
EFFECTS_DISBAFF_FRAMES = 5

EFFECTS_BAFF_IMAGE = "assets/images/effects/+.png"
EFFECTS_BAFF_FRAMES = 5

EFFECTS_BUBBLE_IMAGE = "assets/images/effects/bubble1.png"
EFFECTS_BUBBLE_FRAMES = 4

EFFECTS_MOUTH_IMAGE = "assets/images/effects/mouth2.png"
EFFECTS_MOUTH_FRAMES = 3

NPC_IMAGE = 'assets/images/npc/npc.png'

# Количество кадров для каждой анимации
MICKEYE_FRAMES = {
    'idle': 1,
    'walk': 8,
    'run': 8,
    'jump': 5,
    'attack1': 6,
    'attack2': 5,
    'attack3': 6,
    'defend': 6,
    'hurt': 4,
    'death': 12,
}
MAGICIAN_FRAMES = {
    'idle': 8,
    'walk': 2,
    'run': 8,
    'jump': 2,
    'attack1': 8,
    'attack2': 9,
    'attack3': 9,
    'defend': 3,
    'hurt': 3,
    'death': 7,
}
DAGOR_FRAMES = {
    'idle': 1,
    'walk': 8,
    'run': 8,
    'jump': 10,
    'attack1': 11,
    'attack2': 15,
    'attack3': 13,
    'defend': 7,
    'hurt': 7,
    'death': 10,
}
ANIMATION_FRAMES = {
    'goblin_idle': 4,
    'goblin_run': 8,
    'night_goblin_idle': 9,
    'night_goblin_run': 6,
    'enemy_idle': 6,
    'boss_idle': 1,
    'boss_attack': 1,
    'boss_death': 1
}
# Настройки мира
WORLD_WIDTH = 250
WORLD_HEIGHT = 40
GROUND_LEVEL_OFFSET = 5
PERLIN_SCALE = 0.05
BIOME_SCALE = 0.005
MOUNTAIN_BIOME_THRESHOLD = 0.5
CHUNK_SIZE = 10
CHUNK_RADIUS = 1

# Настройки биомов
BIOME_SETTINGS = {
    'forest': {
        'type': "classic",
        'top_image': GRASS_TILE_IMAGE,
        'ground_image': GROUND_TILE_IMAGE,
        'cave_image': CAVE_TILE_IMAGE,
        'tree': TREE_IMAGE,
        'tree_spawn_chance': 0.4,
        'enemy_spawn_chance': 0.02,
        'night_enemy_spawn_chance': 0.05,
        'music_day': 'assets/audio/music/forest_day.mp3',
        'music_night': 'assets/audio/music/forest_night.mp3',
        'mix': False,
    },
    'forest_winter': {
        'type': "cold",
        'top_image1': GRASS_TILE_IMAGE,
        'ground_image1': GROUND_TILE_IMAGE,
        'top_image2': SNOW_GRASS_IMAGE,
        'ground_image2': SNOW_GROUND_IMAGE,
        'cave_image1': CAVE_TILE_IMAGE,
        'cave_image2': SNOW_CAVE_IMAGE,
        'tree1': TREE_IMAGE,
        'tree2': SNOW_TREE_IMAGE,
        'tree_spawn_chance': 0.001,
        'enemy_spawn_chance': 0.04,
        'night_enemy_spawn_chance': 0.1,
        'music_day': 'assets/audio/music/forest_day.mp3',
        'music_night': 'assets/audio/music/forest_night.mp3',
        'mix': True,
    },
    'winter': {
        'type': "cold",
        'top_image': SNOW_GRASS_IMAGE,
        'ground_image': SNOW_GROUND_IMAGE,
        'cave_image': SNOW_CAVE_IMAGE,
        'tree': SNOW_TREE_IMAGE,
        'tree_spawn_chance': 0.01,
        'enemy_spawn_chance': 0.04,
        'night_enemy_spawn_chance': 0.1,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': False,
    },
    'winter_field': {
        'type': "cold",
        'top_image1': SNOW_GRASS_IMAGE,
        'ground_image1': SNOW_GROUND_IMAGE,
        'top_image2': GRASS_TILE_IMAGE,
        'ground_image2': GROUND_TILE_IMAGE,
        'cave_image1': SNOW_CAVE_IMAGE,
        'cave_image2': CAVE_TILE_IMAGE,
        'tree1': SNOW_TREE_IMAGE,
        'tree2': TREE_IMAGE,
        'tree_spawn_chance': 0.001,
        'enemy_spawn_chance': 0.04,
        'night_enemy_spawn_chance': 0.1,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': True,
    },
    'field': {
        'type': "classic",
        'top_image': GRASS_TILE_IMAGE,
        'ground_image': GROUND_TILE_IMAGE,
        'cave_image': CAVE_TILE_IMAGE,
        'tree': TREE_IMAGE,
        'tree_spawn_chance': 0.05,
        'enemy_spawn_chance': 0.02,
        'night_enemy_spawn_chance': 0.01,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': False,
    },
    'field_desert': {
        'type': "hot",
        'top_image1': GRASS_TILE_IMAGE,
        'ground_image1': GROUND_TILE_IMAGE,
        'top_image2': SAND_GRASS_IMAGE,
        'ground_image2': SAND_GROUND_IMAGE,
        'cave_image1': CAVE_TILE_IMAGE,
        'cave_image2': SAND_CAVE_IMAGE,
        'tree1': TREE_IMAGE,
        'tree2': SAND_TREE_IMAGE,
        'tree_spawn_chance': 0.001,
        'enemy_spawn_chance': 0.05,
        'night_enemy_spawn_chance': 0.08,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': True,
    },
    'desert': {
        'type': "hot",
        'top_image': SAND_GRASS_IMAGE,
        'ground_image': SAND_GROUND_IMAGE,
        'cave_image': SAND_CAVE_IMAGE,
        'tree': SAND_TREE_IMAGE,
        'tree_spawn_chance': 0.01,
        'enemy_spawn_chance': 0.05,
        'night_enemy_spawn_chance': 0.08,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': False,
    },
    'desert_forest': {
        'type': "hot",
        'top_image1': SAND_GRASS_IMAGE,
        'ground_image1': SAND_GROUND_IMAGE,
        'top_image2': GRASS_TILE_IMAGE,
        'ground_image2': GROUND_TILE_IMAGE,
        'cave_image1': SAND_CAVE_IMAGE,
        'cave_image2': CAVE_TILE_IMAGE,
        'tree1': SAND_TREE_IMAGE,
        'tree2': TREE_IMAGE,
        'tree_spawn_chance': 0.001,
        'enemy_spawn_chance': 0.05,
        'night_enemy_spawn_chance': 0.08,
        'music_day': 'assets/audio/music/mountains_day.mp3',
        'music_night': 'assets/audio/music/mountains_night.mp3',
        'mix': True,
    },
}


# Настройки времени суток
DAY_DURATION_SECONDS = 120
FULL_DAY_HOURS = 24
DAY_START_HOUR = 6
NIGHT_START_HOUR = 18

# Цвета для наложения дня/ночи
DAY_COLOR_OVERLAY = (0, 0, 0, 0)
TWILIGHT_COLOR_OVERLAY = (255, 150, 0, 80) #
NIGHT_COLOR_OVERLAY = (0, 0, 50, 150)

# Настройки UI
BAR_WIDTH = 200
BAR_HEIGHT = 20
BAR_MARGIN = 10
INVENTORY_SLOT_SIZE = 40
INVENTORY_SLOT_MARGIN = 5
INVENTORY_NUM_SLOTS = 40
INVENTORY_PADDING = 10

# Настройки врагов
GOBLIN_HEALTH = 70
GOBLIN_DAMAGE = 5
GOBLIN_SPEED = 4

NIGHT_GOBLIN_HEALTH = 120
NIGHT_GOBLIN_DAMAGE = 10
NIGHT_GOBLIN_SPEED = 5

ORK_GOBLIN_HEALTH = 250
ORK_GOBLIN_DAMAGE = 25
ORK_GOBLIN_SPEED = 3

DVARF_GOBLIN_HEALTH = 150
DVARF_GOBLIN_DAMAGE = 7
DVARF_GOBLIN_SPEED = 5

ELF_GOBLIN_HEALTH = 150
ELF_GOBLIN_DAMAGE = 10
ELF_GOBLIN_SPEED = 5

VEDM_GOBLIN_HEALTH = 100
VEDM_GOBLIN_DAMAGE = 15
VEDM_GOBLIN_SPEED = 4

MAG_GOBLIN_HEALTH = 200
MAG_GOBLIN_DAMAGE = 15
MAG_GOBLIN_SPEED = 4

GNOM_GOBLIN_HEALTH = 100
GNOM_GOBLIN_DAMAGE = 5
GNOM_GOBLIN_SPEED = 5

VAMPIR_GOBLIN_HEALTH = 175
VAMPIR_GOBLIN_DAMAGE = 15
VAMPIR_GOBLIN_SPEED = 5

OBOROTEN_GOBLIN_HEALTH = 200
OBOROTEN_GOBLIN_DAMAGE = 20
OBOROTEN_GOBLIN_SPEED = 6

ENEMY_ATTACK_COOLDOWN = 45

HOUSE_DIALOGS = [
    ["Житель: Добрый день.", "Береги себя за городом."],
    ["Житель: Ночи стали опаснее...", "Монстров стало больше."],
    ["Житель: Я слышал, король ищет героя."],
    ["Житель: У нас раньше было спокойно."],
    ["Житель: Лес шепчет по ночам..."],
    ["Житель: Видел свет у старого замка."],
    ["Житель: Торговцы боятся выходить за стены."],
    ["Житель: Когда-то здесь были герои..."],
    ["Житель: Если увидишь короля — будь вежлив."],
    ["Житель: Говорят, в горах проснулся демон."],
    ["Житель: Вода в колодцах стала горькой."],
    ["Житель: Раньше мы торговали с севером... больше нет."],
    ["Житель: Мой сын ушёл в лес и не вернулся."],
    ["Житель: Стража больше не патрулирует ночью."],
    ["Житель: По ночам слышу крики за стенами."],
    ["Житель: Если увидишь факел у руин — беги."],
    ["Житель: Король держится, но устал."],
    ["Житель: Монеты стали тяжёлыми… будто прокляты."],
    ["Житель: Мы платим налоги, но защиты нет."],
    ["Житель: Мы больше не зажигаем свет ночью."],
    ["Житель: Колокол звонил сам по себе."],
    ["Житель: Я запер дверь, но всё равно слышал шаги."],
    ["Житель: Раньше король защищал нас лучше."],
    ["Житель: Говорят, лес помнит кровь."],
    ["Житель: Мой дед погиб в первой войне с тьмой."],
    ["Житель: Иногда мне кажется, что стены шепчут."],
    ["Житель: Я видел, как тень двигалась без хозяина."],
    ["Житель: Если увидишь чёрного волка — беги."],
    ["Житель: Мы больше не хороним по правилам."],
    ["Житель: Торговцы требуют двойную плату."],
    ["Житель: Стражники боятся патрулировать."],
    ["Житель: Письма перестали доходить."],
    ["Житель: Кто-то крадёт еду ночью."],
    ["Житель: В подвале слышны стоны."],
    ["Житель: Мы молимся, но боги молчат."],
    ["Житель: Моя дочь больше не спит."],
    ["Житель: Я не открываю двери незнакомцам."],
    ["Житель: Замок светится по ночам."],
    ["Житель: Если король падёт — падём и мы."],
    ["Житель: У колодца нашли кровь."],
    ["Житель: Старый мост больше не безопасен."],
    ["Житель: Мы слышали рёв за холмами."],
    ["Житель: Вчера пропала корова."],
    ["Житель: Мне снились пылающие города."],
    ["Житель: Говорят, в катакомбах кто-то живёт."],
    ["Житель: Никогда не ешь мясо после заката."],
    ["Житель: Старый жрец исчез."],
    ["Житель: Я видел короля плачущим."],
    ["Житель: Здесь когда-то была церковь."],
]

NPC_DIALOGS = [
    ["Путник: Дороги небезопасны."],
    ["Путник: Видел монстров у мельницы."],
    ["Путник: В замке что-то происходит."],
    ["Путник: Я бы не ходил в лес ночью."],
    ["Путник: Старый замок проклят."],
    ["Путник: Король что-то скрывает."],
    ["Путник: Я видел как король пьёт пиво."],
    ["Путник: Оккуратнее тут."],
    ["Путник: Я потерял брата у старой часовни."],
    ["Путник: Мост на востоке разрушен."],
    ["Путник: В горах слышен рёв."],
    ["Путник: Видел тень без тела."],
    ["Путник: Купцы исчезают один за другим."],
    ["Путник: Король платит, но кровью."],
    ["Путник: Не верь всему, что говорят в замке."],
    ["Путник: Этот мир трещит по швам."],
    ["Путник: Я иду туда, где ещё есть свет."],
    ["Путник: Этот путь проклят."],
    ["Путник: Я потерял спутников в тумане."],
    ["Путник: Ночью звёзды другие."],
    ["Путник: Монеты здесь пахнут кровью."],
    ["Путник: Я слышал крик под землёй."],
    ["Путник: Я больше не верю в спасение."],
    ["Путник: Этот мир не должен был выжить."],
    ["Путник: Я ищу смерть, но она не приходит."],
    ["Путник: Слишком много глаз в темноте."],
    ["Путник: Я видел существо без лица."],
    ["Путник: Моя карта больше не совпадает."],
    ["Путник: В замке заключён древний грех."],
    ["Путник: Король держит мир на цепи."],
    ["Путник: Я слышал, как лес дышит."],
    ["Путник: Здесь нельзя оставаться надолго."],
    ["Путник: Уходи, пока можешь."],
    ["Путник: Всё уже было решено."],
]

BASIC_ITEMS = [
    {"id": "beer", "name": "Пиво", "price": 200},
    {"id": "bread", "name": "Хлеб", "price": 100},
    {"id": "torch", "name": "Факел", "price": 150},
    {"id": "old_sword", "name": "Старый меч", "price": 500},
    {"id": "hp_potion", "name": "Зелье здоровья", "price": 600},
    {"id": "rope", "name": "Верёвка", "price": 120},
    {"id": "oil", "name": "Масло для лампы", "price": 80},
    {"id": "meat", "name": "Сушёное мясо", "price": 150},
    {"id": "lockpick", "name": "Отмычка", "price": 200},
]

FORGE_ITEMS = [
    {"id": "sword_1", "name": "Железный меч", "price": 1000},
    {"id": "sword_2", "name": "Стальной меч", "price": 2000},
    {"id": "sword_3", "name": "Закалённый меч", "price": 4000},
    {"id": "armor_1", "name": "Железная броня", "price": 2500},
    {"id": "armor_2", "name": "Стальная броня", "price": 5000},
    {"id": "shield_1", "name": "Щит", "price": 1800},
    {"id": "cursed_blade", "name": "Проклятый клинок", "price": 8000},
    {"id": "black_armor", "name": "Чёрная броня", "price": 12000},
    {"id": "blood_shield", "name": "Кровавый щит", "price": 6500},
]

MAGIC_ITEMS = [
    {"id": "book_spells", "name": "Книга заклинаний", "price": 320},
    {"id": "staff_air", "name": "Посох воздуха", "price": 275},
    {"id": "scroll_fire", "name": "Свиток огня", "price": 220},
    {"id": "scroll_ice", "name": "Свиток льда", "price": 150},
    {"id": "ring_mana", "name": "Кольцо маны", "price": 300},
    {"id": "hp_up", "name": "+20 HP", "price": 300},
    {"id": "mana_up", "name": "+20 Mana", "price": 400},
    {"id": "stamina_up", "name": "+20 Stamina", "price": 350},
    {"id": "hp_potion", "name": "Зелье здоровья", "price": 350},
    {"id": "mana_potion", "name": "Зелье маны", "price": 260},
    {"id": "stamina_potion", "name": "Зелье выносливости", "price": 255},
    {"id": "scroll_dark", "name": "Свиток тьмы", "price": 500},
    {"id": "ring_blood", "name": "Кольцо крови", "price": 700},
    {"id": "amulet_fear", "name": "Амулет страха", "price": 900},
]

DIALOGS = [
    ["..."],
    ["..."],
    ["..."],
    ["ты слышишь своё имя..."],
    ["Тьма смотрит на тебя.."],
    ["Время здесь течёт иначе."],
    ["ТЫ НЕ ОДИН."],
    ["ОН ПРОСНУЛСЯ."],
    ["НЕ ОБОРАЧИВАЙСЯ."],
]

RARITY_COLORS = {
    "common": (180, 180, 180),
    "uncommon": (80, 200, 120),
    "rare": (80, 120, 255),
    "epic": (170, 80, 255),
    "legendary": (255, 170, 50)
}


CASTLE_KEY_ID = "castle_key"
BOSS_HEALTH = 2000
BOSS_DAMAGE = 30
BOSS_SPEED = 3
BOSS_ATTACK_COOLDOWN = 60
BOSS_SPAWN_DAY = 100

DIFFICULTY_INCREASE_INTERVAL_DAYS = 3

# Настройки звуковых эффектов
SFX_PLAYER_ATTACK = 'assets/audio/sfx/player_attack.wav'
SFX_ENEMY_HIT = 'assets/audio/sfx/enemy_hit.wav'
SFX_ENEMY_HIT = 'assets/audio/sfx/player_hurt.wav'
SFX_ITEM_PICKUP = 'assets/audio/sfx/item_pickup.wav'
SFX_USE_POTION = 'assets/audio/sfx/use_potion.wav'
SFX_BOSS_HIT = 'assets/audio/sfx/enemy_hit.wav'
SFX_BOSS_DEATH = 'assets/audio/sfx/enemy_death.wav'
SFX_BOSS_ATTACK = 'assets/audio/sfx/enemy_attack.wav'
SFX_BUTTON_CLICK = 'assets/audio/sfx/button_click.wav'
SFX_MENU_HOVER = 'assets/audio/sfx/menu_hover.wav'

# Настройки музыки
MUSIC_BOSS_BATTLE = 'assets/audio/music/boss_battle.mp3'
MUSIC_MENU = 'assets/audio/music/menu_music.mp3'

# Настройки предметов
ITEM_DATA = {
    'wooden_sword': {
        'name': 'Деревянный Меч',
        'icon': 'assets/images/items/sword_icon.png',
        'world_sprite': 'assets/images/items/sword_world.png',
        'description': 'Простой деревянный меч. +10 урона.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'max_stack': 1,
        'effect': {'type': 'player_buff', 'value': {'damage_boost': 10}}
    },
    'health_potion': {
        'name': 'Зелье Здоровья',
        'icon': 'assets/images/items/health_potion_icon.png',
        'world_sprite': 'assets/images/items/health_potion_world.png',
        'description': 'Восстанавливает 50 здоровья.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'on_use_sfx': SFX_USE_POTION,
        'max_stack': 5,
        'effect': {'type': 'heal', 'value': 50}
    },
    'mana_potion': {
        'name': 'Зелье Маны',
        'icon': 'assets/images/items/mana_potion_icon.png',
        'world_sprite': 'assets/images/items/mana_potion_world.png',
        'description': 'Восстанавливает 50 маны.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'on_use_sfx': SFX_USE_POTION,
        'max_stack': 5,
        'effect': {'type': 'mana_regen', 'value': 50}
    },
    'gold_coin': {
        'name': 'Золотая Монета',
        'icon': 'assets/images/items/gold_coin_icon.png',
        'world_sprite': 'assets/images/items/gold_coin_world.png',
        'description': 'Блестящая золотая монета.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'max_stack': 99,
        'effect': {'type': 'add_coins', 'value': 1}
    },
    'stone': {
        'name': 'Камень',
        'icon': 'assets/images/items/stone_icon.png',
        'world_sprite': 'assets/images/items/stone_world.png',
        'description': 'Обычный камень.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'max_stack': 20,
        'effect': {}
    },
    'wood': {
        'name': 'Древесина',
        'icon': 'assets/images/items/wood_icon.png',
        'world_sprite': 'assets/images/items/wood_world.png',
        'description': 'Сырая древесина.',
        'on_pickup_sfx': SFX_ITEM_PICKUP,
        'max_stack': 20,
        'effect': {}
    },
}
# Настройки классов персонажей
CLASS_SETTINGS = {
    'Mickeye': {
        'max_health': 150,
        'max_stamina': 120,
        'max_mana': 50,
        'attack_damage': 5,
        'initial_items': {'wooden_sword': 1, 'health_potion': 2}
    },
    'Dagor': {
        'max_health': 100,
        'max_stamina': 150,
        'max_mana': 100,
        'attack_damage': 3,
        'initial_items': {'health_potion': 2},
    },
    'Magician': {
        'max_health': 70,
        'max_stamina': 100,
        'max_mana': 200,
        'attack_damage': 1,
        'initial_items': {'mana_potion': 3, 'health_potion': 1}
    },
}

from runtime_paths import data_directory
SAVE_FILE_PATH = str(data_directory() / 'saves')
