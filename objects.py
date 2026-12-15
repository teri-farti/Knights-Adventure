#object.py
import pygame
from assets_cache import load_image

from UI import *
from settings import *
import random
from item import Item
from quest import *




HOUSE_QUESTS = [
    lambda self: KillQuest(
        quest_id=f"kill_enemy_{id(self)}",
        enemy_type="all",
        amount=random.randint(1, 20),
        reward={"coins": random.randint(50, 500), "exp": random.randint(50, 500)}
    ),

    lambda self: FetchQuest(
        quest_id=f"fetch_wood_{id(self)}",
        item_id="wood",
        amount=random.randint(10, 200),
        reward={"coins": random.randint(50, 500), "exp": random.randint(50, 500)}
    ),
]

KING_STORY = [
    {
        "id": "king_1",
        "dialog": [
            "Король: Герой, королевство в опасности.",
            "Уничтожь врагов вокруг столицы."
        ],
        "quest": lambda: KillQuest(
            "king_kill_1", "bandit", 5,
            {"coins": 200, "exp": 150}
        )
    },
    {
        "id": "king_1",
        "dialog": [
            "Король: Границы дрожат.",
            "Разведка не вернулась."
        ],
        "quest": lambda: KillQuest(
            "king_kill_scouts", "bandit", 3,
            {"coins": 150, "exp": 120}
        )
    },

    {
        "id": "king_2",
        "dialog": [
            "Король: Это были лишь пешки.",
            "Уничтожь их лагерь."
        ],
        "quest": lambda: KillQuest(
            "king_kill_camp", "bandit", 6,
            {"coins": 250, "exp": 180}
        )
    },

    {
        "id": "king_3",
        "dialog": [
            "Король: Враг служит чему-то большему.",
            "Мне нужны доказательства."
        ],
        "quest": lambda: FetchQuest(
            "king_fetch_orders", "dark_orders", 1,
            {"coins": 200, "exp": 150}
        )
    },

    {
        "id": "king_4",
        "dialog": [
            "Король: Значит, слухи правдивы...",
            "Тьма пробуждается."
        ]
    },

    {
        "id": "king_5",
        "dialog": [
            "Король: Маги исчезают.",
            "Найди их башню."
        ],
        "quest": lambda: KillQuest(
            "king_kill_mages", "cultist", 4,
            {"coins": 300, "exp": 220}
        )
    },

    {
        "id": "king_6",
        "dialog": [
            "Король: Ты стал сильнее.",
            "Но и враг не дремлет."
        ]
    },

    {
        "id": "king_7",
        "dialog": [
            "Король: Нам нужен древний ключ.",
            "Он спрятан в руинах."
        ],
        "quest": lambda: FetchQuest(
            "king_fetch_key", "ancient_key", 1,
            {"coins": 350, "exp": 300}
        )
    },

    {
        "id": "king_8",
        "dialog": [
            "Король: Это не тот ключ...",
            "Но он откроет путь."
        ],
        "reward": "castle_key"
    },

    {
        "id": "king_9",
        "dialog": [
            "Король: В другом замке заточён владыка тьмы.",
            "Ты должен покончить с этим."
        ]
    },

    {
        "id": "king_final",
        "dialog": [
            "Король: Если ты не вернёшься...",
            "Пусть история забудет нас."
        ],
        "boss": "dark_lord"
    },
    {
        "id": "king_2",
        "dialog": [
            "Король: Ты доказал свою силу.",
            "Принеси мне древний артефакт."
        ],
        "quest": lambda: FetchQuest(
            "king_fetch", "ancient_relic", 1,
            {"coins": 300, "exp": 250}
        )
    },
    {
        "id": "king_key",
        "dialog": [
            "Король: Вот ключ от проклятого замка.",
            "Там обитает зло."
        ],
        "reward": "castle_key"
    },
    {
        "id": "king_boss",
        "dialog": [
            "Король: Уничтожь тьму в другом замке."
        ],
        "boss": "dark_lord"
    },
    {
        "id": "king_truth",
        "dialog": [
            "Король: Я солгал народу.",
            "Тьма — моя ошибка."
        ]
    },
    {
        "id": "king_choice",
        "dialog": [
            "Король: Ты должен решить судьбу королевства."
        ],
        "choice": [
            ("Поддержать короля", "ending_king"),
            ("Свергнуть короля", "ending_rebel"),
        ]
    },
]

class WorldObject(pygame.sprite.Sprite):
    def __init__(self, x, y, image_path):
        super().__init__()
        self.image_path = image_path
        self.image = load_image(image_path)
        self.rect = self.image.get_rect(topleft=(x, y))


class Tree(WorldObject):
    def __init__(self, x, y, tree):
        super().__init__(x, y, tree)
    def draw(self, surface, offset):
        surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))

class Grates(WorldObject):
    def __init__(self, x, y, image_path, size_x, size_y, house_type="house"):
        super().__init__(x, y, image_path)
        self.image_path = image_path
        self.image = load_image(image_path)
        self.size_x = size_x
        self.size_y = size_y
        self.house_type = house_type

        self.image = pygame.transform.scale(
            self.image,
            (TILE_SIZE * size_x, TILE_SIZE * size_y)
        )

        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, surface, offset):
        surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))

class Interactable(pygame.sprite.Sprite):
    def __init__(self, x, y, w=TILE_SIZE, h=TILE_SIZE):
        super().__init__()
        self.rect = pygame.Rect(x, y, w, h)

    def can_interact(self, player):
        return self.rect.colliderect(player.rect.inflate(10, 10))

    def interact(self, game):
        pass

class InteractionManager:
    def __init__(self):
        self.current = None
        self.interact_cooldown = 0

    def update(self, game, objects=None):
        if self.interact_cooldown > 0:
            self.interact_cooldown -= game.clock.get_time() / 1000

        self.current = None
        if objects is None:
            objects = game.world.objects

        for obj in objects:
            if isinstance(obj, Interactable) and obj.can_interact(game.player):
                self.current = obj
                break

    def handle_event(self, event, game):
        if game.ui.current_window:
            return

        if self.interact_cooldown > 0:
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self.current:
                self.current.interact(game)
                self.interact_cooldown = 2

    def draw_hint(self, screen, font, offset=pygame.Vector2(0, 0)):
        if self.current:
            pos = self.current.rect.center + offset
            text = font.render("[E]", True, (255, 255, 255))
            text = pygame.transform.scale(
                text,
                (TILE_SIZE // 2, TILE_SIZE // 2)
            )
            screen.blit(
                text,
                (pos[0] - text.get_width() // 2, 325)
            )


class House(Interactable):
    def __init__(self, x, y, image_path, size_x, size_y, house_type="house"):
        super().__init__(x, y)
        self.image_path = image_path
        self.image = load_image(image_path)
        self.size_x = size_x
        self.size_y = size_y
        self.house_type = house_type

        self.image = pygame.transform.scale(
            self.image,
            (TILE_SIZE * size_x, TILE_SIZE * size_y)
        )

        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, surface, offset):
        surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))

    def interact(self, game):
        roll = random.random()

        if roll < 0.5:
            game.ui.open(DialogUI(random.choice(HOUSE_DIALOGS)))

        elif roll < 0.6:
            quest = random.choice(HOUSE_QUESTS)(self)
            game.ui.open(DialogChoiceUI(
                ["Житель: Мне нужна помощь."],
                [
                    ("Помочь", lambda g: g.quest_manager.add(quest)),
                    ("Отказаться", None)
                ]
            ))

        elif roll < 0.7:
            game.ui.open(ShopUI("Домашняя лавка", BASIC_ITEMS))

        else:
            game.ui.open(DialogUI(["В доме тихо..."]))


class CastleEntrance(House):
    def interact(self, game):
        state = game.current_state
        state.exiting = True
        state.fade_alpha = 0
        state.pending_transition = "castle"


class EnemyCastleEntrance(House):
    def interact(self, game):
        player = game.player

        if game.campaign.stage < 4:
            game.ui.open(DialogUI([
                "Ворота заперты.",
                "На них древняя магическая печать.",
                "Кажется, нужен ключ..."
            ]))
            return

        state = game.current_state
        state.exiting = True
        state.fade_alpha = 0
        state.pending_transition = "enemy_castle"


class MageTower(House):
    def interact(self, game):
        game.ui.open(DialogChoiceUI(
            ["Маг: Магия — опасная сила."],
            [
                ("Купить заклинания", lambda g:
                    g.ui.open(ShopUI("Башня мага",MAGIC_ITEMS))
                ),
                ("Уйти", None)
            ]))


class Forge(House):
    def interact(self, game):
        game.ui.open(DialogChoiceUI(
            ["Кузнец: Что тебе нужно?"],
            [
                ("Показать товары", lambda g:
                    g.ui.open(ShopUI("Кузница",FORGE_ITEMS))
                ),
                ("Уйти", None)
            ]))

class NPC(Interactable):
    def __init__(self, x, y, dialog, can_walk=True, see=True):
        super().__init__(x, y, 40, 60)
        self.see = see
        if self.see:
            self.image = pygame.image.load(NPC_IMAGE).convert_alpha()
            self.rect = self.image.get_rect(topleft=(x, y))

        self.dialog = dialog
        self.can_walk = can_walk
        self.speed = random.choice([-1, 1])
        self.dir = random.choice([-1, 1])
        self.walk_timer = random.randint(60, 180)

    def update(self, dt):
        if not self.can_walk:
            return

        self.walk_timer -= 1
        if self.walk_timer <= 0:
            self.dir *= -1
            self.walk_timer = random.randint(60, 180)

        self.rect.x += self.dir * self.speed

    def interact(self, game):
        roll = random.random()
        # 10% — магазин
        if roll < 0.1:
            game.ui.open(ShopUI(
                "Торговец",
                BASIC_ITEMS
            ))
        # 20% — квест
        elif roll < 0.3:
            quest = random.choice(HOUSE_QUESTS)(self)
            game.ui.open(DialogChoiceUI(
                [
                    "Путник, мне нужна твоя помощь.",
                    "Монстры напали на деревню. Ты поможешь?"
                ],
                [
                    ("Да, я помогу", lambda g: g.quest_manager.add(quest)),
                    ("Нет, мне некогда", None)
                ]
            ))
        # 70% — диалог
        elif roll < 0.6:
            game.ui.open(DialogUI(random.choice(NPC_DIALOGS)))
        else:
            game.ui.open(DialogUI(self.dialog))
    def draw(self, surface, offset):
        if self.see:
            surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))


class KingNPC(NPC):
    def __init__(self, x, y, can_walk=False):
        super().__init__(x, y, dialog=[], can_walk=can_walk, see=False)
        self.image = pygame.image.load(NPC_IMAGE).convert_alpha()
        self.image = pygame.transform.scale(
            self.image,
            (TILE_SIZE * 5, TILE_SIZE * 5)
        )
        self.rect = self.image.get_rect(topleft=(x, y))
        self.quest = KillQuest(
            quest_id=f"house_kill_{id(self)}",
            enemy_type="bandit",
            amount=10,
            reward={"coins": 250, "exp": 500}
        )
        self.story_index = 0
        self.current_quest_id = None
        self.optional_given = False

    def interact(self, game):
        if game.is_multiplayer and not game.is_host:
            game.ui.open(DialogUI(['Король: Пусть предводитель отряда подойдёт ко мне.', game.campaign.objective]))
            return
        game.ui.open(DialogUI(game.campaign.talk_to_king()))
        if game.campaign.stage == 1 and sum(e.current_health > 0 for e in game.enemies) < 3:
            game.spawn_enemies(game.difficulty_level)
        if game.campaign.stage == 4:
            game.player.current_health = game.player.max_health
            game.player.current_mana = game.player.max_mana
