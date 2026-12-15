from localization import Font, t as tr, UserText, fit_image
# game_states.py
import os
import threading

import pygame
import sys


from enemy import BossEnemy
from settings import *
from game_data import has_save_file, list_save_files, save_game, load_game  # Импортируем save_game, load_game
from objects import *
import random
from item import Item
import math
from enum import Enum

class GameState:
    def __init__(self, game):
        self.game = game
    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, surface):
        pass

    def on_screen_resize(self, logical_width, logical_height):
        """
        Базовый метод для обработки изменения размера экрана.
        По умолчанию не делает ничего, но может быть переопределен.
        Параметры logical_width, logical_height - это SCREEN_WIDTH, SCREEN_HEIGHT из settings.
        """
        # Это место, где вы бы перезагружали и масштабировали фоновые изображения
        # под ЛОГИЧЕСКОЕ разрешение, если они должны быть адаптивными.
        # Например:
        # self.background_image = pygame.transform.scale(pygame.image.load(SOME_BACKGROUND_PATH).convert_alpha(), (logical_width, logical_height))
        pass

    def play_state_music(self):
        """Метод для проигрывания музыки, специфичной для состояния."""
        pass


class MainMenuState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.title_text = self.title_font.render("Knights Adventure", True, WHITE)
        self.title_rect = self.title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))

        self.background_image = pygame.image.load(MENU_BACKGROUND_IMAGE).convert_alpha()
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

        button_width = 420
        button_height = 50
        button_y_offset = 30

        # Позиции кнопок относительно ЛОГИЧЕСКОГО разрешения
        self.new_game_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            SCREEN_HEIGHT // 2 - button_height * 1.5,
            button_width, button_height
        )
        self.multiplayer_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.new_game_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.load_game_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.multiplayer_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.settings_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.load_game_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.exit_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.settings_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.hovered_button = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Левая кнопка мыши
                # Масштабируем координаты клика из координат окна в логические координаты display_surface
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.new_game_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(CharacterCreationState(self.game))
                elif self.multiplayer_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.change_state(self.game.states["multiplayer_new"])
                elif self.load_game_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(LoadGameState(self.game))
                elif self.settings_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["settings"])
                elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    pygame.quit()
                    sys.exit()
        elif event.type == pygame.MOUSEMOTION:
            # Масштабируем координаты мыши для наведения
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

            current_hovered = None
            if self.new_game_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'new_game'
            elif self.multiplayer_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'mul_new_game'
            elif self.load_game_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'load_game'
            elif self.settings_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'settings'
            elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'exit'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

    def update(self):
        pass

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        surface.blit(self.title_text, self.title_rect)

        # Кнопка "Одиночная игра"
        new_game_button_color = GRAY if self.hovered_button == 'new_game' else BLACK
        pygame.draw.rect(surface, new_game_button_color, self.new_game_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.new_game_button_rect, 2, border_radius=10)
        new_game_text = self.button_font.render("Одиночная игра", True, WHITE)
        new_game_text = fit_image(new_game_text, self.new_game_button_rect.width - 20)
        new_game_text_rect = new_game_text.get_rect(center=self.new_game_button_rect.center)
        surface.blit(new_game_text, new_game_text_rect)

        # Кнопка "Многопользовательская игра"
        multiplayer_game_button_color = GRAY if self.hovered_button == 'mul_new_game' else BLACK
        pygame.draw.rect(surface, multiplayer_game_button_color, self.multiplayer_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.multiplayer_button_rect, 2, border_radius=10)
        multiplayer_game_text = self.button_font.render("Многопользовательская игра", True, WHITE)
        multiplayer_game_text = fit_image(multiplayer_game_text, self.multiplayer_button_rect.width - 20)
        multiplayer_game_text_rect = multiplayer_game_text.get_rect(center=self.multiplayer_button_rect.center)
        surface.blit(multiplayer_game_text, multiplayer_game_text_rect)

        # Кнопка "Загрузить игру"
        load_game_button_color = GRAY if self.hovered_button == 'load_game' else BLACK
        pygame.draw.rect(surface, load_game_button_color, self.load_game_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.load_game_button_rect, 2, border_radius=10)
        load_game_text = self.button_font.render("Загрузить игру", True, WHITE)
        load_game_text = fit_image(load_game_text, self.load_game_button_rect.width - 20)
        load_game_text_rect = load_game_text.get_rect(center=self.load_game_button_rect.center)
        surface.blit(load_game_text, load_game_text_rect)

        # Кнопка "Настройки"
        settings_button_color = GRAY if self.hovered_button == 'settings' else BLACK
        pygame.draw.rect(surface, settings_button_color, self.settings_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.settings_button_rect, 2, border_radius=10)
        settings_text = self.button_font.render("Настройки", True, WHITE)
        settings_text = fit_image(settings_text, self.settings_button_rect.width - 20)
        settings_text_rect = settings_text.get_rect(center=self.settings_button_rect.center)
        surface.blit(settings_text, settings_text_rect)

        # Кнопка "Выход"
        exit_button_color = GRAY if self.hovered_button == 'exit' else BLACK
        pygame.draw.rect(surface, exit_button_color, self.exit_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.exit_button_rect, 2, border_radius=10)
        exit_text = self.button_font.render("Выход", True, WHITE)
        exit_text = fit_image(exit_text, self.exit_button_rect.width - 20)
        exit_text_rect = exit_text.get_rect(center=self.exit_button_rect.center)
        surface.blit(exit_text, exit_text_rect)

    def play_state_music(self):
        self.game.music_manager.play_music(MUSIC_MENU, loop=-1)


class CharacterCreationState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.input_font = Font(FONT_PATH, FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.background_image = pygame.image.load(MENU_BACKGROUND_IMAGE).convert_alpha()
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

        self.player_name_input = "Герой"
        self.available_classes = ["Mickeye", "Dagor", "Magician"]  # ДОБАВЛЕН "Дальник"
        self.selected_class_index = 0  # Индекс выбранного класса (0: Воин, 1: Дальник, 2: маг)
        self.player_class = self.available_classes[self.selected_class_index]  # Текущий выбранный класс

        self.active_input_field = "player_name"  # 'player_name', 'world_name'

        self.title_text = self.title_font.render("Создание персонажа", True, WHITE)
        self.title_rect = self.title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 8))

        # Позиции полей ввода и кнопок
        input_width = 300
        input_height = 40
        self.spacing_input_to_classes = 120  # Отступ между полем ввода мира и кнопками классов
        self.spacing_class_buttons = 15  # УМЕНЬШЕНО: Расстояние между кнопками классов
        self.spacing_classes_to_start = 60  # Отступ между кнопками классов и кнопкой "Начать"
        self.spacing_start_to_back = 30  # Отступ между кнопками "Начать" и "Назад"



        self.world_name_input = ""
        self.world_name_input_rect = pygame.Rect(SCREEN_WIDTH // 2 - input_width // 2, SCREEN_HEIGHT // 4, input_width,
                                           input_height)
        self.name_input_rect = pygame.Rect(SCREEN_WIDTH // 2 - input_width // 2,
                    self.world_name_input_rect.bottom,
                    input_width, input_height)

        button_width = 200
        button_height = 50

        # Динамическое позиционирование кнопок классов
        self.class_button_rects = []
        current_y_for_classes = self.world_name_input_rect.bottom + self.spacing_input_to_classes

        for i, class_name in enumerate(self.available_classes):
            rect = pygame.Rect(
                SCREEN_WIDTH // 2 - button_width // 2,
                current_y_for_classes + i * (button_height + self.spacing_class_buttons),
                button_width, button_height
            )
            self.class_button_rects.append(rect)

        # Кнопка "Начать приключение"
        # Используем последнюю кнопку класса для отступа
        last_class_button_bottom = self.class_button_rects[
            -1].bottom if self.class_button_rects else self.world_name_input_rect.bottom
        self.start_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2, SCREEN_HEIGHT // 1.5 + self.spacing_classes_to_start,
            button_width, button_height
        )
        self.back_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2, self.start_button_rect.bottom + self.spacing_start_to_back,
            button_width, button_height
        )

        self.hovered_button = None  # Для отслеживания наведения мыши

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.name_input_rect.collidepoint(scaled_mouse_pos):
                    self.active_input_field = "player_name"
                elif self.world_name_input_rect.collidepoint(scaled_mouse_pos):
                    self.active_input_field = "world_name"
                else:
                    # Проверяем клики по кнопкам классов
                    for i, rect in enumerate(self.class_button_rects):
                        if rect.collidepoint(scaled_mouse_pos):
                            self.game.music_manager.play_button_click()
                            self.selected_class_index = i
                            self.player_class = self.available_classes[self.selected_class_index]
                            break  # Выходим после обработки клика
                    else:  # Если ни одна кнопка класса не была нажата
                        if self.start_button_rect.collidepoint(scaled_mouse_pos):
                            self.game.music_manager.play_button_click()
                            player_name = self.player_name_input if self.player_name_input else tr("Герой")
                            self.game.input_new_game(player_name, self.player_class)
                            self.continue_creation()
                        elif self.back_button_rect.collidepoint(scaled_mouse_pos):
                            self.game.music_manager.play_button_click()
                            self.game.change_state(self.game.previous_state)
                        else:  # Если клик вне активных полей и кнопок
                            self.active_input_field = None

        elif event.type == pygame.KEYDOWN:
            if self.active_input_field == "player_name":
                if event.key == pygame.K_BACKSPACE:
                    self.player_name_input = self.player_name_input[:-1]
                elif event.key == pygame.K_RETURN:
                    self.active_input_field = None  # Выйти из режима ввода
                else:
                    # Ограничение длины ввода, чтобы текст не выходил за границы поля
                    if self.input_font.render(UserText(self.player_name_input + event.unicode), True,
                                              BLACK).get_width() < self.name_input_rect.width - 10:
                        self.player_name_input += event.unicode
            elif self.active_input_field == "world_name":
                if event.key == pygame.K_BACKSPACE:
                    self.world_name_input = self.world_name_input[:-1]
                elif event.key == pygame.K_RETURN:
                    self.active_input_field = None
                else:
                    # Ограничение длины ввода
                    if self.input_font.render(UserText(self.world_name_input + event.unicode), True,
                                              BLACK).get_width() < self.world_name_input_rect.width - 10:
                        self.world_name_input += event.unicode
            elif event.key == pygame.K_UP:  # Навигация по классам
                self.selected_class_index = (self.selected_class_index - 1) % len(self.available_classes)
                self.player_class = self.available_classes[self.selected_class_index]
                self.game.music_manager.play_menu_hover()
            elif event.key == pygame.K_DOWN:  # Навигация по классам
                self.selected_class_index = (self.selected_class_index + 1) % len(self.available_classes)
                self.player_class = self.available_classes[self.selected_class_index]
                self.game.music_manager.play_menu_hover()
            elif event.key == pygame.K_RETURN and self.active_input_field is None:  # Нажатие Enter для запуска игры
                # Если активного поля ввода нет, то Enter может запустить игру
                player_name = self.player_name_input if self.player_name_input else tr("Герой")
                self.game.input_new_game(player_name, self.player_class)
                self.continue_creation()
            elif event.key == pygame.K_ESCAPE:  # Возврат в главное меню
                self.game.music_manager.play_button_click()
                self.game.change_state(self.game.previous_state)


        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            current_hovered = None

            # Проверка наведения на кнопки классов
            for i, rect in enumerate(self.class_button_rects):
                if rect.collidepoint(scaled_mouse_pos):
                    current_hovered = f'class_{i}'  # Уникальное имя для каждой кнопки класса
                    break  # Выходим после нахождения
            else:  # Если не навели на кнопки классов
                if self.start_button_rect.collidepoint(scaled_mouse_pos):
                    current_hovered = 'start'
                elif self.back_button_rect.collidepoint(scaled_mouse_pos):
                    current_hovered = 'back'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

    def continue_creation(self):
        if self.game.is_multiplayer and not self.game.is_host:
            self.game.start_new_game(tr('Совместный мир'), self.game.client.world_seed, 250, 1)
        else:
            self.game.change_state(self.game.states['new_game'])

    def update(self):
        pass

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        surface.blit(self.title_text, self.title_rect)



        # Поле ввода имени игрока
        pygame.draw.rect(surface, WHITE if self.active_input_field == "player_name" else GRAY, self.name_input_rect,
                         border_radius=5)
        name_text_surface = self.input_font.render(f"Имя:", True, WHITE)
        surface.blit(name_text_surface, (self.name_input_rect.x - 100, self.name_input_rect.y + 5))

        name_text_surface = self.input_font.render(UserText(self.player_name_input), True, BLACK)
        surface.blit(name_text_surface, (self.name_input_rect.x + 5, self.name_input_rect.y + 5))

        # Кнопки выбора класса (теперь динамически отрисовываются)
        for i, class_rect in enumerate(self.class_button_rects):
            if self.available_classes[i] == "Mickeye":
                class_name = "Ближник"
            elif self.available_classes[i] == "Magician":
                class_name = "Маг"
            elif self.available_classes[i] == "Dagor":
                class_name = "Дальник"
            button_color = BLACK  # Цвет по умолчанию

            # Подсветка при наведении
            if self.hovered_button == f'class_{i}':
                button_color = GRAY
            # Подсветка для выбранного класса
            if i == self.selected_class_index:
                button_color = BLACK  # Или другой цвет для активного выбора

            # Отрисовка фона для выбранного класса (серая подсветка)
            if i == self.selected_class_index:
                # Рисуем серый фон перед кнопкой, чтобы он был под ней
                highlight_rect = class_rect.inflate(10, 10)  # Немного больше, чем кнопка
                color = RED
                if self.selected_class_index == 0:
                    color = RED
                elif self.selected_class_index == 1:
                    color = GREEN
                elif self.selected_class_index == 2:
                    color = BLUE
                pygame.draw.rect(surface, color, highlight_rect, border_radius=10)

            pygame.draw.rect(surface, button_color, class_rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, class_rect, 2, border_radius=10)
            class_text = self.button_font.render(class_name, True, WHITE)
            class_text_rect = class_text.get_rect(center=class_rect.center)
            surface.blit(class_text, class_text_rect)

        # Кнопка "Начать приключение"
        start_button_color = GRAY if self.hovered_button == 'start' else BLACK
        pygame.draw.rect(surface, start_button_color, self.start_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.start_button_rect, 2, border_radius=10)
        start_text = self.button_font.render("Продолжить", True, WHITE)
        start_text_rect = start_text.get_rect(center=self.start_button_rect.center)
        surface.blit(start_text, start_text_rect)

        # Кнопка "Назад"
        back_button_color = GRAY if self.hovered_button == 'back' else BLACK
        pygame.draw.rect(surface, back_button_color, self.back_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.back_button_rect, 2, border_radius=10)
        back_text = self.button_font.render("Назад", True, WHITE)
        back_text_rect = back_text.get_rect(center=self.back_button_rect.center)
        surface.blit(back_text, back_text_rect)

    def on_screen_resize(self, logical_width, logical_height):
        pass


class NewGameState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.background_image = pygame.image.load(MENU_BACKGROUND_IMAGE).convert_alpha()
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

        self.title_text = self.title_font.render("Новый мир", True, WHITE)
        self.title_rect = self.title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 8))

        input_width = 300
        input_height = 40
        self.spacing_input_to_classes = 120
        self.active_input_field = "world_name"  # 'player_name', 'world_name'

        self.input_font = Font(FONT_PATH, FONT_SIZE)
        self.world_name_input = tr("Мир")
        self._world_name_is_default = True
        self.name_input_rect = pygame.Rect(SCREEN_WIDTH // 2 - input_width // 2, SCREEN_HEIGHT // 4, input_width,
                                           input_height)
        self.world_name_input_rect = pygame.Rect(SCREEN_WIDTH // 2 - input_width // 2,
                    self.name_input_rect.bottom,
                    input_width, input_height)
        self.hovered_ui = None

        self.seed_input = f"{random.randint(0, 1000000)}"  # сид мира
        self.active_input_field = "world_name"  # 'world_name', 'seed'

        # rect для поля сида (ниже имени мира)
        self.seed_input_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - input_width // 2,
            self.world_name_input_rect.bottom + 15,
            input_width,
            input_height
        )

        self.world_size_input_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 150,
            self.seed_input_rect.bottom + 30,
            300,
            40
        )

        self.world_size_colors = {
            "Small": (0, 255, 0),  # зелёный
            "Medium": (255, 255, 0),  # жёлтый
            "Large": (255, 0, 0)   # красный
        }
        self.difficulty_colors = {
            "Easy": (0, 255, 0),  # зелёный
            "Normal": (255, 255, 0),  # жёлтый
            "Hard": (255, 0, 0),   # красный
            "Insane": (120, 0, 0)  # красный
        }

        self.difficulty_input_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 150,
            self.seed_input_rect.bottom + 80,
            300,
            40
        )

        # ===== Размер мира =====
        self.world_sizes = ["Small", "Medium", "Large"]
        self.selected_world_size = "Medium"

        # ===== Сложность =====
        self.difficulties = ["Easy", "Normal", "Hard", "Insane"]
        self.selected_difficulty = "Normal"

        self.world_size_buttons = []
        btn_w, btn_h = 120, 40
        start_y = self.seed_input_rect.bottom + 30

        for i, size in enumerate(self.world_sizes):
            rect = pygame.Rect(
                SCREEN_WIDTH // 2 - 200 + i * (btn_w + 20),
                start_y,
                btn_w,
                btn_h
            )
            self.world_size_buttons.append((size, rect))

        self.difficulty_buttons = []
        start_y += btn_h + 20

        for i, diff in enumerate(self.difficulties):
            rect = pygame.Rect(
                SCREEN_WIDTH // 2 - 260 + i * (btn_w + 20),
                start_y,
                btn_w,
                btn_h
            )
            self.difficulty_buttons.append((diff, rect))

        self.random_seed_button_rect = pygame.Rect(
            self.seed_input_rect.right + 10,
            self.seed_input_rect.y,
            40,
            40
        )

        self.backtick_count = 0
        self.debug_input_mode = False

        self.world_size_input = ""
        self.difficulty_input = ""



        self.player_class = "Mickeye"  # Класс героя
        self.player_name = "Герой" # Имя героя

        button_width = 200
        button_height = 50
        button_y_offset = 70

        self.spacing_input_to_classes = 120  # Отступ между полем ввода мира и кнопками классов
        self.spacing_class_buttons = 15  # УМЕНЬШЕНО: Расстояние между кнопками классов
        self.spacing_classes_to_start = 60  # Отступ между кнопками классов и кнопкой "Начать"
        self.spacing_start_to_back = 30  # Отступ между кнопками "Начать" и "Назад"

        self.continue_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2, SCREEN_HEIGHT // 1.5 + self.spacing_classes_to_start,
            button_width, button_height
        )
        self.back_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2, self.continue_button_rect.bottom + self.spacing_start_to_back,
            button_width, button_height
        )

        self.hovered_button = None

    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:



                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.debug_input_mode:
                    if self.world_size_input_rect.collidepoint(scaled_mouse_pos):
                        self.active_input_field = "world_size_input"
                    elif self.difficulty_input_rect.collidepoint(scaled_mouse_pos):
                        self.active_input_field = "difficulty_input"

                if self.world_name_input_rect.collidepoint(scaled_mouse_pos):
                    self.active_input_field = "world_name"
                elif self.seed_input_rect.collidepoint(scaled_mouse_pos):
                    self.active_input_field = "seed"
                elif self.random_seed_button_rect.collidepoint(scaled_mouse_pos):
                    self.seed_input = str(random.randint(0, 1_000_000))

                for size, rect in self.world_size_buttons:
                    if rect.collidepoint(scaled_mouse_pos):
                        self.selected_world_size = size
                        self.game.music_manager.play_button_click()

                for diff, rect in self.difficulty_buttons:
                    if rect.collidepoint(scaled_mouse_pos):
                        self.selected_difficulty = diff
                        self.game.music_manager.play_button_click()

                if self.continue_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(PlayingState(self.game))  # Переходим к game
                    world_name = self.world_name_input if self.world_name_input else tr("Мир")
                    seed = self.seed_input if self.seed_input else None
                    if self.debug_input_mode:
                        size = self.world_size_input
                        difficulty = self.difficulty_input

                    else:
                        if self.selected_world_size  == "Small":
                            size = 250
                        elif self.selected_world_size  == "Medium":
                            size = 500
                        elif self.selected_world_size  == "Large":
                            size = 1000
                        else:
                            size = 250

                        if self.selected_difficulty == "Easy":
                            difficulty = 1
                        elif self.selected_difficulty == "Normal":
                            difficulty = 2
                        elif self.selected_difficulty == "Hard":
                            difficulty = 3
                        elif self.selected_difficulty == "Insane":
                            difficulty = 5
                        else:
                            difficulty = 1
                    difficulty = int(difficulty)
                    size = int(size)
                    self.game.start_new_game(
                        world_name,
                        seed,
                        size,
                        difficulty
                    )
                    self.world_name_input = tr("Мир")
                    self._world_name_is_default = True
                    self.seed_input = f"{random.randint(0, 1000000)}"
                elif self.back_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(CharacterCreationState(self.game))
        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (
                event.pos[0] / self.game.scale_x,
                event.pos[1] / self.game.scale_y
            )

            new_hover = None

            # Основные кнопки
            if self.continue_button_rect.collidepoint(scaled_mouse_pos):
                new_hover = self.continue_button_rect
            elif self.back_button_rect.collidepoint(scaled_mouse_pos):
                new_hover = self.back_button_rect

            # Размер мира
            for _, rect in self.world_size_buttons:
                if rect.collidepoint(scaled_mouse_pos):
                    new_hover = rect

            # Сложность
            for _, rect in self.difficulty_buttons:
                if rect.collidepoint(scaled_mouse_pos):
                    new_hover = rect

            # Кнопка случайного сида
            if self.random_seed_button_rect.collidepoint(scaled_mouse_pos):
                new_hover = self.random_seed_button_rect

            if new_hover != self.hovered_ui:
                if new_hover:
                    self.game.music_manager.play_menu_hover()
                self.hovered_ui = new_hover

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKQUOTE:
                self.backtick_count += 1
                if self.backtick_count >= 5:
                    self.debug_input_mode = not self.debug_input_mode
                    self.backtick_count = 0
                return
            if self.active_input_field in (
                    "world_name",
                    "seed",
                    "world_size_input",
                    "difficulty_input"
            ):
                if self.active_input_field == "world_name":
                    current_text = self.world_name_input
                    self._world_name_is_default = False
                    rect = self.world_name_input_rect
                elif self.active_input_field == "seed":
                    current_text = self.seed_input
                    rect = self.seed_input_rect
                elif self.active_input_field == "world_size_input":
                    current_text = self.world_size_input
                    rect = self.world_size_input_rect
                else:
                    current_text = self.difficulty_input
                    rect = self.difficulty_input_rect

                if event.key == pygame.K_BACKSPACE:
                    current_text = current_text[:-1]
                elif event.key == pygame.K_RETURN:
                    self.active_input_field = None
                else:
                    if self.input_font.render(UserText(current_text + event.unicode), True, BLACK).get_width() < rect.width - 10:
                        current_text += event.unicode

                if self.active_input_field == "world_name":
                    self.world_name_input = current_text
                elif self.active_input_field == "seed":
                    self.seed_input = current_text
                elif self.active_input_field == "world_size_input":
                    self.world_size_input = current_text
                else:
                    self.difficulty_input = current_text

    def update(self):
        pass

    def draw_hover_overlay(self, surface, rect, alpha=100):
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay.fill((255, 255, 255, alpha))  # светлое затемнение
        surface.blit(overlay, rect.topleft)

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        surface.blit(self.title_text, self.title_rect)

        # Поле ввода имени мира
        pygame.draw.rect(surface, WHITE if self.active_input_field == "world_name" else GRAY,
                         self.world_name_input_rect, border_radius=5)
        world_name_surface = self.input_font.render(f"Мир:", True, WHITE)
        surface.blit(world_name_surface, (self.world_name_input_rect.x - 100, self.world_name_input_rect.y + 5))

        world_name_text_surface = self.input_font.render(UserText(self.world_name_input), True, BLACK)
        surface.blit(world_name_text_surface, (self.world_name_input_rect.x + 5, self.world_name_input_rect.y + 5))

        # Поле ввода сида
        pygame.draw.rect(
            surface,
            WHITE if self.active_input_field == "seed" else GRAY,
            self.seed_input_rect,
            border_radius=5
        )

        if not self.debug_input_mode:
            for size, rect in self.world_size_buttons:
                pygame.draw.rect(surface, BLACK, rect, border_radius=6)

                if self.hovered_ui == rect:
                    self.draw_hover_overlay(surface, rect)

                base_color = self.world_size_colors[size]
                color = base_color if size == self.selected_world_size else WHITE
                pygame.draw.rect(surface, color, rect, 2, border_radius=6)

                text = self.input_font.render(size, True, WHITE)
                surface.blit(text, text.get_rect(center=rect.center))
        if not self.debug_input_mode:
            for diff, rect in self.difficulty_buttons:
                pygame.draw.rect(surface, BLACK, rect, border_radius=6)

                if self.hovered_ui == rect:
                    self.draw_hover_overlay(surface, rect)

                base_color = self.difficulty_colors[diff]
                color = base_color if diff == self.selected_difficulty else WHITE
                pygame.draw.rect(surface, color, rect, 2, border_radius=6)

                text = self.input_font.render(diff, True, WHITE)
                surface.blit(text, text.get_rect(center=rect.center))

        color = GRAY if self.hovered_ui == self.random_seed_button_rect else BLACK
        pygame.draw.rect(surface, color, self.random_seed_button_rect, border_radius=6)
        pygame.draw.rect(surface, WHITE, self.random_seed_button_rect, 2, border_radius=6)
        dice = self.input_font.render("r", True, WHITE)
        surface.blit(dice, dice.get_rect(center=self.random_seed_button_rect.center))

        if self.debug_input_mode:
            # World size input
            pygame.draw.rect(
                surface,
                WHITE if self.active_input_field == "world_size_input" else GRAY,
                self.world_size_input_rect,
                border_radius=5
            )
            ws_label = self.input_font.render("World size:", True, WHITE)
            surface.blit(ws_label, (self.world_size_input_rect.x - 215, self.world_size_input_rect.y))
            ws_text = self.input_font.render(self.world_size_input, True, BLACK)
            surface.blit(ws_text, (self.world_size_input_rect.x + 5, self.world_size_input_rect.y + 8))

            # Difficulty input
            pygame.draw.rect(
                surface,
                WHITE if self.active_input_field == "difficulty_input" else GRAY,
                self.difficulty_input_rect,
                border_radius=5
            )
            diff_label = self.input_font.render("Difficulty:", True, WHITE)
            surface.blit(diff_label, (self.difficulty_input_rect.x - 200, self.difficulty_input_rect.y))
            diff_text = self.input_font.render(self.difficulty_input, True, BLACK)
            surface.blit(diff_text, (self.difficulty_input_rect.x + 5, self.difficulty_input_rect.y + 8))

        seed_label = self.input_font.render("Seed:", True, WHITE)
        surface.blit(seed_label, (self.seed_input_rect.x - 100, self.seed_input_rect.y + 5))

        seed_text_surface = self.input_font.render(self.seed_input, True, BLACK)
        surface.blit(seed_text_surface, (self.seed_input_rect.x + 5, self.seed_input_rect.y + 5))

        # Кнопка "Начать приключение"
        start_button_color = GRAY if self.hovered_ui == self.continue_button_rect else BLACK
        pygame.draw.rect(surface, start_button_color, self.continue_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.continue_button_rect, 2, border_radius=10)
        start_text = self.button_font.render("Сгенерировать", True, WHITE)
        start_text_rect = start_text.get_rect(center=self.continue_button_rect.center)
        surface.blit(start_text, start_text_rect)

        # Кнопка "Назад"
        back_button_color = GRAY if self.hovered_ui == self.back_button_rect else BLACK
        pygame.draw.rect(surface, back_button_color, self.back_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.back_button_rect, 2, border_radius=10)
        back_text = self.button_font.render("Назад", True, WHITE)
        back_text_rect = back_text.get_rect(center=self.back_button_rect.center)
        surface.blit(back_text, back_text_rect)

    def on_screen_resize(self, logical_width, logical_height):
        pass


from panels import SaveMenu as LoadGameState


class MultiplayerMenuState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.background_image = pygame.image.load(MENU_BACKGROUND_IMAGE).convert_alpha()
        self.background_image = pygame.transform.scale(
            self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.title_text = self.title_font.render("Мультиплеер", True, WHITE)
        self.title_rect = self.title_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 6)
        )

        button_width = 240
        button_height = 55
        spacing = 20

        self.host_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            SCREEN_HEIGHT // 2 - button_height - spacing,
            button_width, button_height
        )

        self.join_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.host_button_rect.bottom + spacing,
            button_width, button_height
        )

        self.back_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.join_button_rect.bottom + spacing * 2,
            button_width, button_height
        )

        self.hovered_button = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x,
                   event.pos[1] / self.game.scale_y)

            if self.host_button_rect.collidepoint(pos):
                self.game.music_manager.play_button_click()
                try:
                    from server import GameServer
                    self.game.server = GameServer()
                    threading.Thread(
                        target=self.game.server.start, daemon=True
                    ).start()
                    self.game.is_multiplayer = True
                    self.game.is_host = True
                    from client import GameClient
                    self.game.client = GameClient('127.0.0.1')
                    self.game.change_state(CharacterCreationState(self.game))
                except OSError as exc:
                    self.error = 'Не удалось создать сервер. Возможно, порт 7777 уже занят.'
                    self.game.close_network()

            elif self.join_button_rect.collidepoint(pos):
                self.game.music_manager.play_button_click()
                self.game.change_state(JoinServerState(self.game))

            elif self.back_button_rect.collidepoint(pos):
                self.game.music_manager.play_button_click()
                self.game.change_state(self.game.states["main_menu"])

        elif event.type == pygame.MOUSEMOTION:
            pos = (event.pos[0] / self.game.scale_x,
                   event.pos[1] / self.game.scale_y)

            current = None
            if self.host_button_rect.collidepoint(pos):
                current = "host"
            elif self.join_button_rect.collidepoint(pos):
                current = "join"
            elif self.back_button_rect.collidepoint(pos):
                current = "back"

            if current != self.hovered_button:
                if current:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        surface.blit(self.title_text, self.title_rect)

        if getattr(self, 'error', ''):
            text = self.button_font.render(self.error[:70], True, RED)
            surface.blit(text, (30, SCREEN_HEIGHT - 65))
        self._draw_button(surface, self.host_button_rect, "Создать сервер", "host")
        self._draw_button(surface, self.join_button_rect, "Подключиться", "join")
        self._draw_button(surface, self.back_button_rect, "Назад", "back")

    def _draw_button(self, surface, rect, text, key):
        color = GRAY if self.hovered_button == key else BLACK
        pygame.draw.rect(surface, color, rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)

        txt = self.button_font.render(text, True, WHITE)
        surface.blit(txt, txt.get_rect(center=rect.center))


class JoinServerState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.input_font = Font(FONT_PATH, FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.background_image = pygame.image.load(MENU_BACKGROUND_IMAGE).convert_alpha()
        self.background_image = pygame.transform.scale(
            self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.title_text = self.title_font.render("Подключение", True, WHITE)
        self.title_rect = self.title_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 6)
        )

        input_width = 320
        input_height = 40

        self.ip_input = ""
        self.active_input = True

        self.ip_input_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - input_width // 2,
            SCREEN_HEIGHT // 2 - 40,
            input_width, input_height
        )

        button_width = 220
        button_height = 55
        spacing = 20

        self.connect_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.ip_input_rect.bottom + spacing,
            button_width, button_height
        )

        self.back_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.connect_button_rect.bottom + spacing,
            button_width, button_height
        )

        self.hovered_button = None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and self.active_input:
            if event.key == pygame.K_BACKSPACE:
                self.ip_input = self.ip_input[:-1]
            elif event.key == pygame.K_RETURN:
                self._connect()
            else:
                self.ip_input += event.unicode

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x,
                   event.pos[1] / self.game.scale_y)

            if self.connect_button_rect.collidepoint(pos):
                self._connect()

            elif self.back_button_rect.collidepoint(pos):
                self.game.music_manager.play_button_click()
                self.game.change_state(self.game.states["multiplayer_new"])

        elif event.type == pygame.MOUSEMOTION:
            pos = (event.pos[0] / self.game.scale_x,
                   event.pos[1] / self.game.scale_y)

            current = None
            if self.connect_button_rect.collidepoint(pos):
                current = "connect"
            elif self.back_button_rect.collidepoint(pos):
                current = "back"

            if current != self.hovered_button:
                if current:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current

    def _connect(self):
        if not self.ip_input:
            return
        from client import GameClient
        try:
            self.game.close_network()
            self.game.client = GameClient(self.ip_input.strip())
            self.game.is_multiplayer = True
            self.game.is_host = False
            self.game.change_state(CharacterCreationState(self.game))
        except (OSError, ConnectionError) as exc:
            self.error = 'Не удалось подключиться. Проверьте адрес сервера и подключение к сети.'
            self.game.close_network()

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        surface.blit(self.title_text, self.title_rect)

        pygame.draw.rect(
            surface,
            WHITE if self.active_input else GRAY,
            self.ip_input_rect,
            border_radius=5
        )

        label = self.input_font.render("IP сервера:", True, WHITE)
        surface.blit(label, (self.ip_input_rect.x - 120, self.ip_input_rect.y + 5))

        ip_text = self.input_font.render(self.ip_input, True, BLACK)
        surface.blit(ip_text, (self.ip_input_rect.x + 5, self.ip_input_rect.y + 5))

        if getattr(self, 'error', ''):
            surface.blit(self.input_font.render(self.error[:85], True, RED), (40, SCREEN_HEIGHT - 65))
        self._draw_button(surface, self.connect_button_rect, "Подключиться", "connect")
        self._draw_button(surface, self.back_button_rect, "Назад", "back")

    def _draw_button(self, surface, rect, text, key):
        color = GRAY if self.hovered_button == key else BLACK
        pygame.draw.rect(surface, color, rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)

        txt = self.button_font.render(text, True, WHITE)
        surface.blit(txt, txt.get_rect(center=rect.center))

class NetworkPlayer:
    def __init__(self, player_id, name):
        self.id = player_id
        self.name = name
        self.pos = pygame.Vector2(0, 0)
        self.dir = 1
        self.state = "idle"
        self.hp = 100

    def apply_state(self, data):
        self.pos.x = data["x"]
        self.pos.y = data["y"]
        self.dir = data["dir"]
        self.state = data["state"]
        self.hp = data["hp"]

from panels import InventoryPanel as InventoryUI


class PlayingState(GameState):
    def __init__(self, game):
        super().__init__(game)
        self.current_interactable = None
        self.ui_font = Font(FONT_PATH, UI_FONT_SIZE)

        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)
        self.skill_tree_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 270, SCREEN_HEIGHT // 2 - 350, 50, 50
        )
        self.quest_button_rect = pygame.Rect(
            self.skill_tree_button_rect.centerx + 50, SCREEN_HEIGHT // 2 - 350,
            50, 50
        )

        self.inventory_button_rect = pygame.Rect(
            self.quest_button_rect.centerx + 50,
            SCREEN_HEIGHT // 2 - 350,
            50, 50
        )

        self.inventory_image = pygame.image.load(BACKPACK_IMAGE).convert_alpha()
        self.inventory_image = pygame.transform.scale(
            self.inventory_image, (SCREEN_HEIGHT // 16, SCREEN_WIDTH // 27)
        )

        self.inventory_open = False


        self.quest_image = pygame.image.load(QUEST_IMAGE).convert_alpha()
        self.quest_image = pygame.transform.scale(self.quest_image, (SCREEN_HEIGHT // 10, SCREEN_WIDTH // 27))
        self.skill_tree_image = pygame.image.load(TREE_ATTACK_IMAGE).convert_alpha()
        self.skill_tree_image = pygame.transform.scale(self.skill_tree_image, (SCREEN_HEIGHT // 16, SCREEN_WIDTH // 27))

        self.network_players = {}
        self.chat_messages = []
        self.chat_input = ""
        self.chat_open = False

        self.pending_transition = None
        self.entering = True
        self.fade_alpha = 255
        self.exiting = False

        self.message_box = None
        self.interaction = InteractionManager()
        self.hovered_button = None
        self.buttons = []  # Для динамически создаваемых кнопок
        self.inventory_ui = InventoryUI(self.game)

        self.is_multiplayer = False
        self.is_host = False
        self.client = None
        self.server = None


    def handle_event(self, event):
        # Обработка событий для игрока (движение, атака и т.д.)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_t and self.game.is_multiplayer:
                self.chat_open = not self.chat_open
                return
            if self.chat_open:
                if event.key == pygame.K_BACKSPACE:
                    self.chat_input = self.chat_input[:-1]
                elif event.key == pygame.K_RETURN:
                    self.send_chat()
                    self.chat_open = False
                elif event.key == pygame.K_ESCAPE:
                    self.chat_open = False
                else:
                    self.chat_input = (self.chat_input + event.unicode)[:240]
                return
        if self.inventory_open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.inventory_button_rect.collidepoint(pos):
                self.inventory_open = False
                self.inventory_ui.drag_from_index = None
                return
        if self.inventory_open:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.inventory_open = False
                return
            self.inventory_ui.handle_event(event)
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                return
        elif self.inventory_ui.handle_quickbar(event):
            return
        self.game.ui.handle_event(event, self.game)
        if self.game.ui.current_window:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.inventory_button_rect.collidepoint(pos):
                self.inventory_open = True
                return
            if self.skill_tree_button_rect.collidepoint(pos):
                self.game.change_state(self.game.states['skill_tree'])
                return
            if self.quest_button_rect.collidepoint(pos):
                self.game.change_state(self.game.states['quest_log'])
                return
        self.interaction.handle_event(event, self.game)
        if self.message_box:
            self.message_box.handle_event(event)
            if not self.message_box.open:
                self.message_box = None
            return

        if self.game.player:
            self.game.player.handle_event(event)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["pause"])
        if self.game.player.current_health <= 0:
            self.game.change_state(self.game.states["game_over"])
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Левая кнопка мыши (атака или рубка)
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.skill_tree_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["skill_tree"])
                elif self.quest_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["quest_log"])
                elif self.inventory_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.inventory_open = not self.inventory_open

                    # Если игрок атаковал, проверяем рубку дерева
        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

            current_hovered = None
            if self.skill_tree_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'skill_tree_button'
            elif self.quest_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'quest_button'
            elif self.inventory_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'inventory_button'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

    def send_chat(self):
        if not self.chat_input:
            return

        if self.game.client:
            self.game.client.send_chat(self.chat_input)
        self.chat_input = ""

    def draw_chat(self, surface):
        y = SCREEN_HEIGHT - 160
        for msg in self.game.chat_messages[-5:]:
            txt = self.ui_font.render(UserText(msg), True, WHITE)
            surface.blit(txt, (20, y))
            y += 22

        if self.chat_open:
            pygame.draw.rect(surface, BLACK, (20, SCREEN_HEIGHT - 40, 400, 30))
            pygame.draw.rect(surface, WHITE, (20, SCREEN_HEIGHT - 40, 400, 30), 2)
            txt = self.ui_font.render(UserText(self.chat_input), True, WHITE)
            surface.blit(txt, (25, SCREEN_HEIGHT - 35))

    def update(self):
        # размер биом-чанка (в тайлах)
        if not self.game.is_multiplayer or self.game.is_host:
            self.game.game_time.update(self.game.dt)
        player_x = self.game.player.rect.centerx
        if self.game.world.get_biome_at_world_x:
            biome = self.game.world.get_biome_at_world_x(player_x)
            self.game.background.set_biome(biome)



        self.game.background.update_wind(self.game.dt)
        self.game.background.update_blood_moon(self.game.dt)
        self.game.background.update_clouds()
        self.game.background.update_transition(self.game.dt)
        self.game.background.update_weather(self.game.dt)
        self.game.background.set_day_phase(self.game.game_time.day_phase)
        self.game.background.update_cloud_fade(self.game.dt)
        self.game.background.update_light(self.game.dt)

        dt = self.game.clock.get_time() / 1000.0  # В секундах
        self.game.ui.update(self.game.clock.get_time() / 1000)
        self.interaction.update(self.game)
        self.current_interactable = self.interaction.current

        for obj in self.game.world.objects:
            if isinstance(obj, Interactable) and obj.can_interact(self.game.player):
                self.current_interactable = obj
                break

        for obj in self.game.world.objects:
            if abs(obj.rect.centerx - player_x) < SCREEN_WIDTH and hasattr(obj, "update"):
                obj.update(dt)

        if self.game.player:
            others = [row['x'] for row in self.game.network_players.values()
                      if row.get('scene') == 'playing'] if self.game.is_host else []
            self.game.world.ensure_chunks(self.game.player.rect.centerx, others)
            self.game.player.update(self.game.world.collision_tiles(self.game.player.rect), self.game.enemies, self.game.world.objects, dt, self.game.camera.offset, self.game)
            p = self.game.player

            # левая граница
            if p.rect.left < 0:
                p.rect.left = 0
                p.pos.x = p.rect.x

            # правая граница
            world_right = self.game.world.width * TILE_SIZE
            if p.rect.right > world_right:
                p.rect.right = world_right
                p.pos.x = p.rect.x

            # нижняя граница (если вдруг провалился)
            world_bottom = WORLD_HEIGHT * TILE_SIZE
            if p.rect.bottom > world_bottom:
                p.rect.bottom = world_bottom
                p.pos.y = p.rect.y
                p.vel_y = 0
                p.on_ground = True
            self.game.camera.update()

            if self.game.player.is_attacking:
                self.game.player.check_attack_hit(self.game.enemies, self.game)
            # Обновление врагов
            for enemy in self.game.enemies.copy():
                if self.game.is_multiplayer and not self.game.is_host:
                    continue
                from network import nearest_target
                target = nearest_target(self.game, enemy.rect, 'playing')
                if enemy.current_health > 0 and abs(enemy.rect.centerx - target.rect.centerx) > SCREEN_WIDTH * 1.5:
                    continue
                enemy.update(target.rect, self.game.world.collision_tiles(enemy.rect), self.game.game_time.day_phase, target.on_ground, target, self.game.enemies)
                if target is not self.game.player and enemy.is_attacking and enemy.enemy_type not in ('mag', 'vedm') and enemy.rect.inflate(25, 10).colliderect(target.rect):
                    target.take_damage(enemy.damage)
                    enemy.is_attacking = False
                if enemy.current_health <= 0:
                    enemy.play_death_sfx()
                    self.game.campaign.enemy_killed(enemy.enemy_type)
                    self.game.quest_manager.handle_event({'type': 'enemy_killed', 'enemy_type': enemy.enemy_type})
                    self.game.player.add_coins(15)
                    self.game.player.gain_exp(25)
                    self.game.enemies.remove(enemy)
                    # Спавн предметов при смерти врага
                    for item in enemy.spawn_loot():
                        self.game.items_on_ground.add(item)
                    print(f"Враг {enemy.enemy_type} побежден!")

            # Обновление предметов на земле
            for item in self.game.items_on_ground:
                item.update(self.game.world.collision_tiles(item.rect))
                # Проверяем, если предмет упал за пределы мира, удаляем его
                if item.rect.y > WORLD_HEIGHT * TILE_SIZE + 100:  # Немного ниже мира
                    self.game.items_on_ground.remove(item)

            # Проверка коллизий игрока с врагами (для получения урона)
            # Это должно быть в Player, но для простоты пока здесь
            if (not self.game.is_multiplayer or self.game.is_host) and not self.game.player.is_hurt and not self.game.player.is_dead:
                for enemy in self.game.enemies:
                    if enemy.rect.colliderect(self.game.player.rect) and enemy.is_attacking:
                        # Проверяем, находится ли игрок в зоне атаки врага и атакует ли враг
                        distance = math.sqrt((self.game.player.rect.centerx - enemy.rect.centerx) ** 2 + (
                                    self.game.player.rect.centery - enemy.rect.centery) ** 2)
                        if distance < TILE_SIZE * 1.5:  # Условное расстояние атаки врага
                            damag = random.randint(-3, 3)
                            self.game.player.take_damage(enemy.damage + damag)
                            enemy.attack_cooldown_timer = ENEMY_ATTACK_COOLDOWN  # Перезапускаем кулдаун атаки врага, чтобы избежать спама уроном
                            enemy.is_attacking = False  # Завершаем анимацию атаки врага после нанесения урона
                            break  # Выходим, чтобы игрок не получал урон от нескольких врагов одновременно
        if not self.game.is_multiplayer or self.game.is_host:
            self.game.player.pickup_items(self.game.items_on_ground, self.game.player_inventory, self.game)
        if self.game.player.current_health <= 0:
            self.game.change_state(self.game.states['game_over'])
            return
        if self.exiting:
            self.fade_alpha += 300 * dt
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.exiting = False
                if self.pending_transition == "enemy_castle":
                    self.game.last_world_pos = self.game.player.rect.midbottom
                    self.game.change_state(self.game.states["enemy_castle"])
                    self.game.states["enemy_castle"].enter()
                    self.pending_transition = None

                if self.pending_transition == "castle":
                    game = self.game
                    game.last_world_pos = game.player.rect.midbottom

                    game.change_state(game.states["castle"])
                    castle = game.states["castle"]
                    castle.exiting = False
                    castle.entering = True
                    castle.fade_alpha = 255

                    player = game.player
                    player.rect.midbottom = (SCREEN_WIDTH // 16, SCREEN_HEIGHT - 75)
                    player.pos = pygame.Vector2(player.rect.topleft)
                    player.vel_y = 0
                    player.on_ground = True

                    self.pending_transition = None

        if self.entering:
            self.fade_alpha -= 300 * dt
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.entering = False

    def draw(self, surface):
        # Отрисовка мира (тайлов)
        self.game.background.draw_weather(surface)
        self.game.background.draw_lighting(surface)
        self.game.background.draw_background(surface, 0)
        self.game.background.draw_sun_or_moon(surface,  self.game.game_time.day_phase, self.game.game_time.current_time_of_day_hours / 24)
        self.game.background.draw_clouds(surface)
        self.game.background.draw_details(surface, self.game.camera.offset.x)

        self.game.world.draw(surface, self.game.camera.offset)

        # Отрисовка враговф
        for enemy in self.game.enemies:
            enemy.draw(surface, self.game.camera.offset)

        # Отрисовка предметов на земле
        for item in self.game.items_on_ground:
            item.draw(surface, self.game.camera.offset)

        # Отрисовка игрока
        if self.game.player:
            self.game.player.draw(surface, self.game.camera.offset)

        # Отрисовка UI
        self.game.draw_hud(surface)  # Перенесено в метод Game класса Game

        self.draw_chat(surface)
        from network import draw_players
        draw_players(self.game, surface, self.game.camera.offset, 'playing')
        objective = self.ui_font.render(self.game.campaign.objective, True, (245, 220, 160))
        surface.blit(objective, (20, SCREEN_HEIGHT - 190))
        if self.game.is_multiplayer and self.game.client and not self.game.client.connected:
            surface.blit(self.ui_font.render('Связь с сервером потеряна. Esc — меню.', True, RED), (20, SCREEN_HEIGHT - 220))
        # ВСЕГДА
        self.inventory_ui.draw_quickbar(surface)

        self.game.ui.draw(surface)
        if self.game.castle_scene:
            self.game.castle_scene.draw(surface)
            self.game.player.draw(surface, pygame.Vector2(0, 0))

        self.interaction.draw_hint(surface, self.ui_font, self.game.camera.offset)


        if self.message_box:
            self.message_box.draw(surface, self.ui_font)
        if self.inventory_open:
            self.inventory_ui.draw(surface)

        skill_tree_button_color = GRAY if self.hovered_button == 'skill_tree_button' else BLACK
        pygame.draw.rect(surface, skill_tree_button_color, self.skill_tree_button_rect, border_radius=2)
        pygame.draw.rect(surface, WHITE, self.skill_tree_button_rect, 2, border_radius=2)
        skill_tree_text_rect = self.quest_image.get_rect(center=self.skill_tree_button_rect.center)
        surface.blit(self.quest_image, skill_tree_text_rect)

        quest_button_color = GRAY if self.hovered_button == 'quest_button' else BLACK
        pygame.draw.rect(surface, quest_button_color, self.quest_button_rect, border_radius=2)
        pygame.draw.rect(surface, WHITE, self.quest_button_rect, 2, border_radius=2)
        quest_text_rect = self.skill_tree_image.get_rect(center=self.quest_button_rect.center)
        surface.blit(self.skill_tree_image, quest_text_rect)

        inv_color = GRAY if self.hovered_button == 'inventory_button' else BLACK
        pygame.draw.rect(surface, inv_color, self.inventory_button_rect, border_radius=2)
        pygame.draw.rect(surface, WHITE, self.inventory_button_rect, 2)
        inv_rect = self.inventory_image.get_rect(center=self.inventory_button_rect.center)
        surface.blit(self.inventory_image, inv_rect)

        # Отображение текущего дня и времени

        # Наложение для дня/ночи
        overlay_color = self.game.game_time.get_overlay_color()
        if overlay_color[3] > 0:  # Только если есть прозрачность
            overlay_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay_surface.fill(overlay_color)
            surface.blit(overlay_surface, (0, 0))

        # Полоска здоровья босса (если есть и жив)
        if self.game.boss_enemy and self.game.boss_enemy.current_health > 0:
            boss_bar_width = 300
            boss_bar_height = 20
            boss_bar_x = (SCREEN_WIDTH - boss_bar_width) // 2
            boss_bar_y = 50

            # Фоновая полоска
            pygame.draw.rect(surface, RED, (boss_bar_x, boss_bar_y, boss_bar_width, boss_bar_height), border_radius=5)

            # Текущее здоровье
            health_percentage = self.game.boss_enemy.current_health / self.game.boss_enemy.max_health
            current_bar_width = int(boss_bar_width * health_percentage)
            pygame.draw.rect(surface, GREEN, (boss_bar_x, boss_bar_y, current_bar_width, boss_bar_height),
                             border_radius=5)

            # Текст здоровья
            health_text = self.ui_font.render(
                f"Босс: {self.game.boss_enemy.current_health}/{self.game.boss_enemy.max_health}", True, WHITE)
            text_rect = health_text.get_rect(
                center=(boss_bar_x + boss_bar_width // 2, boss_bar_y + boss_bar_height // 2))
            surface.blit(health_text, text_rect)

        if self.exiting:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, min(255, int(self.fade_alpha))))
            surface.blit(fade, (0, 0))
        if self.entering:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, int(self.fade_alpha)))
            surface.blit(fade, (0, 0))


    def on_screen_resize(self, logical_width, logical_height):
        # Здесь нет rects, которые требуют масштабирования, так как все в игровом мире
        # будет масштабироваться вместе с display_surface. UI элементы (бары, текст)
        # отрисовываются прямо на display_surface, и их координаты тоже относительно нее.
        # Единственное, что нужно учесть - это если у вас есть абсолютные координаты UI
        # например, (20, 20), то при изменении размера экрана они останутся (20, 20)
        # на логической поверхности. Если вы хотите, чтобы они двигались вместе с изменением
        # окна, нужно будет пересчитывать их относительно logical_width/height.
        pass


class PauseState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.title_text = self.title_font.render("Пауза", True, WHITE)
        self.title_rect = self.title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 8))

        button_width = 250
        button_height = 50
        button_y_offset = 30

        # Позиции кнопок
        self.continue_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            SCREEN_HEIGHT // 2.5 - button_height * 2,
            button_width, button_height
        )
        self.settings_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.continue_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.save_game_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.settings_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.load_game_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.save_game_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.main_menu_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.load_game_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.exit_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.main_menu_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.hovered_button = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.continue_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.previous_game_state)
                elif self.settings_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["settings"])
                elif self.save_game_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.save_current_game()
                    self.game.change_state(self.game.previous_game_state)
                elif self.load_game_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(LoadGameState(self.game))
                elif self.main_menu_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["main_menu"])
                elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    pygame.quit()
                    sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.music_manager.play_button_click()
                self.game.change_state(self.game.previous_game_state)
        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            current_hovered = None
            if self.continue_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'continue'
            elif self.settings_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'settings'
            elif self.save_game_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'save_game'
            elif self.load_game_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'load_game'
            elif self.main_menu_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'main_menu'
            elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'exit'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

    def update(self):
        pass

    def draw(self, surface):
        # Затемняем фоновый экран игры (делаем его слегка прозрачным)
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))  # Черный с 150 альфа (0-255)
        surface.blit(s, (0, 0))

        surface.blit(self.title_text, self.title_rect)

        # Кнопка "Продолжить"
        continue_button_color = GRAY if self.hovered_button == 'continue' else BLACK
        pygame.draw.rect(surface, continue_button_color, self.continue_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.continue_button_rect, 2, border_radius=10)
        continue_text = self.button_font.render("Продолжить", True, WHITE)
        continue_text_rect = continue_text.get_rect(center=self.continue_button_rect.center)
        surface.blit(continue_text, continue_text_rect)

        # Кнопка "Настройки"
        settings_button_color = GRAY if self.hovered_button == 'settings' else BLACK
        pygame.draw.rect(surface, settings_button_color, self.settings_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.settings_button_rect, 2, border_radius=10)
        settings_text = self.button_font.render("Настройки", True, WHITE)
        settings_text_rect = settings_text.get_rect(center=self.settings_button_rect.center)
        surface.blit(settings_text, settings_text_rect)

        # Кнопка "Сохранить игру"
        save_game_button_color = GRAY if self.hovered_button == 'save_game' else BLACK
        pygame.draw.rect(surface, save_game_button_color, self.save_game_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.save_game_button_rect, 2, border_radius=10)
        save_game_text = self.button_font.render("Сохранить игру", True, WHITE)
        save_game_text_rect = save_game_text.get_rect(center=self.save_game_button_rect.center)
        surface.blit(save_game_text, save_game_text_rect)

        # Кнопка "Загрузить игру"
        load_game_button_color = GRAY if self.hovered_button == 'load_game' else BLACK
        pygame.draw.rect(surface, load_game_button_color, self.load_game_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.load_game_button_rect, 2, border_radius=10)
        load_game_text = self.button_font.render("Загрузить игру", True, WHITE)
        load_game_text_rect = load_game_text.get_rect(center=self.load_game_button_rect.center)
        surface.blit(load_game_text, load_game_text_rect)

        # Кнопка "Вернуться в главное меню"
        main_menu_button_color = GRAY if self.hovered_button == 'main_menu' else BLACK
        pygame.draw.rect(surface, main_menu_button_color, self.main_menu_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.main_menu_button_rect, 2, border_radius=10)
        main_menu_text = self.button_font.render("Главное меню", True, WHITE)
        main_menu_text_rect = main_menu_text.get_rect(center=self.main_menu_button_rect.center)
        surface.blit(main_menu_text, main_menu_text_rect)

        # Кнопка "Выход"
        exit_button_color = GRAY if self.hovered_button == 'exit' else BLACK
        pygame.draw.rect(surface, exit_button_color, self.exit_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.exit_button_rect, 2, border_radius=10)
        exit_text = self.button_font.render("Выход", True, WHITE)
        exit_text_rect = exit_text.get_rect(center=self.exit_button_rect.center)
        surface.blit(exit_text, exit_text_rect)

    def on_screen_resize(self, logical_width, logical_height):
        pass


class GameOverState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = Font(FONT_PATH, MENU_FONT_SIZE)
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)

        self.title_text = self.title_font.render("Игра Окончена", True, RED)
        self.title_rect = self.title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))

        button_width = 250
        button_height = 50
        button_y_offset = 60

        self.new_game_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            SCREEN_HEIGHT // 2 - button_height,
            button_width, button_height
        )
        self.main_menu_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.new_game_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.exit_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - button_width // 2,
            self.main_menu_button_rect.bottom + button_y_offset,
            button_width, button_height
        )
        self.hovered_button = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.new_game_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(CharacterCreationState(self.game))
                elif self.main_menu_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["main_menu"])
                elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    pygame.quit()
                    sys.exit()
        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            current_hovered = None
            if self.new_game_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'new_game'
            elif self.main_menu_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'main_menu'
            elif self.exit_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'exit'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

    def update(self):
        pass

    def draw(self, surface):
        self.game.background.draw_background(surface, 0)
        self.game.background.draw_sun_or_moon(surface, self.game.game_time.day_phase,
                                              self.game.game_time.current_time_of_day_hours / 24)
        self.game.background.draw_clouds(surface)
        self.game.background.draw_details(surface, 0)
        surface.blit(self.title_text, self.title_rect)

        new_game_button_color = GRAY if self.hovered_button == 'new_game' else BLACK
        pygame.draw.rect(surface, new_game_button_color, self.new_game_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.new_game_button_rect, 2, border_radius=10)
        new_game_text = self.button_font.render("Начать новую игру", True, WHITE)
        new_game_text_rect = new_game_text.get_rect(center=self.new_game_button_rect.center)
        surface.blit(new_game_text, new_game_text_rect)

        main_menu_button_color = GRAY if self.hovered_button == 'main_menu' else BLACK
        pygame.draw.rect(surface, main_menu_button_color, self.main_menu_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.main_menu_button_rect, 2, border_radius=10)
        main_menu_text = self.button_font.render("Вернуться в главное меню", True, WHITE)
        main_menu_text_rect = main_menu_text.get_rect(center=self.main_menu_button_rect.center)
        surface.blit(main_menu_text, main_menu_text_rect)

        exit_button_color = GRAY if self.hovered_button == 'exit' else BLACK
        pygame.draw.rect(surface, exit_button_color, self.exit_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.exit_button_rect, 2, border_radius=10)
        exit_text = self.button_font.render("Выход", True, WHITE)
        exit_text_rect = exit_text.get_rect(center=self.exit_button_rect.center)
        surface.blit(exit_text, exit_text_rect)

    def on_screen_resize(self, logical_width, logical_height):
        pass


# Класс для управления игровым временем
class GameTime:
    def __init__(self, game):
        self.game = game

        self.current_time_of_day_hours = 8.0  # Начало дня (8:00)
        self.day_duration_in_seconds = DAY_DURATION_SECONDS  # Полная продолжительность дня/ночи
        self.current_day = 1
        self.days_passed = 0
        self.day_phase = 'day'  # 'day', 'night', 'dawn', 'dusk'

    def update(self, dt):
        self.current_time_of_day_hours += (dt / self.day_duration_in_seconds) * 24

        if self.current_time_of_day_hours >= 24:
            self.current_time_of_day_hours -= 24
            self.current_day += 1
            self.days_passed += 1

        # Обновление фазы дня/ночи
        if 6 <= self.current_time_of_day_hours < 8:
            self.day_phase = 'dawn'
        elif 8 <= self.current_time_of_day_hours < 18:
            self.day_phase = 'day'
        elif 18 <= self.current_time_of_day_hours < 20:
            self.day_phase = 'dusk'
        else:
            self.day_phase = 'night'

    def reset(self):
        self.current_time_of_day_hours = 8.0  # Начало дня (8:00)
        self.day_duration_in_seconds = DAY_DURATION_SECONDS  # Полная продолжительность дня/ночи
        self.current_day = 1
        self.days_passed = 0
        self.day_phase = 'day'  # 'day', 'night', 'dawn', 'dusk'

    def get_overlay_color(self):
        # Определяем цвет и прозрачность наложения в зависимости от времени суток
        if self.day_phase == 'day':
            return (0, 0, 0, 0)  # Полностью прозрачный (нет наложения)
        elif self.day_phase == 'night':
            return (0, 0, 0, 150)  # Темнота
        elif self.day_phase == 'dawn':
            # Переход от темноты к свету
            # Расчет прозрачности от 150 до 0 за 2 часа (6-8)
            alpha = 150 - (self.current_time_of_day_hours - 6) * (150 / 2)
            return (0, 0, 0, int(max(0, min(150, alpha))))
        elif self.day_phase == 'dusk':
            # Переход от света к темноте
            # Расчет прозрачности от 0 до 150 за 2 часа (18-20)
            alpha = (self.current_time_of_day_hours - 18) * (150 / 2)
            return (0, 0, 0, int(max(0, min(150, alpha))))
        return (0, 0, 0, 0)  # По умолчанию
from panels import SettingsMenu as SettingsMenuState


class QuestLogState:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 24)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(self.game.previous_state)

    def update(self):
        pass

    def draw(self, surface):
        surface.fill((8, 8, 12))
        title = self.font.render("Квесты", True, WHITE)
        surface.blit(title, (580, 40))

        y = 120
        for quest in self.game.quest_manager.active_quests:
            status = "✓" if quest.completed else "•"
            color = GREEN if quest.completed else WHITE

            title = self.font.render(f"[{status}] {tr(quest.title)}", True, color)
            surface.blit(title, (500, y))
            y += 30

            if not quest.completed:
                desc = self.font.render(quest.description, True, GRAY)
                surface.blit(desc, (500, y))
                y += 25

                progress = self.font.render(
                    f"{quest.progress}/{quest.required}",
                    True,
                    GRAY
                )
                surface.blit(progress, (500, y))
                y += 25

                win = self.font.render(
                    f"Награда: {quest.reward}",
                    True,
                    YELLOW
                )
                surface.blit(win, (500, y))
                y += 40
        if y == 120:
            text = f"Квестов нет."
            rendered = self.font.render(text, True, WHITE)
            surface.blit(rendered, (540, 340))



class CastleState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.game = game

        # фон = вся локация
        self.background = pygame.image.load(
            KINDOM_BACKGROUND_IMAGE
        ).convert()
        self.background = pygame.transform.scale(
            self.background, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        # UI / interaction
        self.ui_font = Font(FONT_PATH, UI_FONT_SIZE)
        self.interaction = InteractionManager()
        self.current_interactable = None

        self.inventory_open = False
        self.inventory_ui = InventoryUI(self.game)

        self.hovered_button = None

        self.exiting = False
        self.fade_alpha = 255
        self.entering = True
        self.skill_tree_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 270, SCREEN_HEIGHT // 2 - 350, 50, 50
        )
        self.quest_button_rect = pygame.Rect(
            self.skill_tree_button_rect.centerx + 50, SCREEN_HEIGHT // 2 - 350,
            50, 50
        )

        self.quest_image = pygame.image.load(QUEST_IMAGE).convert_alpha()
        self.quest_image = pygame.transform.scale(self.quest_image, (SCREEN_HEIGHT // 10, SCREEN_WIDTH // 27))
        self.skill_tree_image = pygame.image.load(TREE_ATTACK_IMAGE).convert_alpha()
        self.skill_tree_image = pygame.transform.scale(self.skill_tree_image, (SCREEN_HEIGHT // 16, SCREEN_WIDTH // 27))
        # NPC — король
        self.king = KingNPC(
            SCREEN_WIDTH - 300,
            SCREEN_HEIGHT - 400,
            can_walk=False
        )

        # коллизии (FakeTile как в мире)
        self.floor = FakeTile(
            pygame.Rect(0, SCREEN_HEIGHT - 75, SCREEN_WIDTH, 40)
        )
        self.button_font = Font(FONT_PATH, BUTTON_FONT_SIZE)
        self.walls = [
            FakeTile(pygame.Rect(0, 0, SCREEN_WIDTH, 40)),          # потолок
            FakeTile(pygame.Rect(0, 0, 20, SCREEN_HEIGHT)),  # левая
            FakeTile(pygame.Rect(SCREEN_WIDTH - 200, 0, 40, SCREEN_HEIGHT))
        ]
        self.inventory_button_rect = pygame.Rect(
            self.quest_button_rect.centerx + 50,
            SCREEN_HEIGHT // 2 - 350,
            50, 50
        )

        self.inventory_image = pygame.image.load(BACKPACK_IMAGE).convert_alpha()
        self.inventory_image = pygame.transform.scale(
            self.inventory_image, (SCREEN_HEIGHT // 16, SCREEN_WIDTH // 27)
        )
        # выход из замка
        self.exit_rect = pygame.Rect(0, 0, 45, SCREEN_HEIGHT)

        self.message_box = None


        # список объектов как в мире
        self.objects = [self.king]

    def start_exit(self):
        if self.exiting:
            return
        self.exiting = True
        self.fade_alpha = 0

    # =========================
    # EVENTS
    # =========================
    def handle_event(self, event):

        if self.message_box:
            self.message_box.handle_event(event)
            if not self.message_box.open:
                self.message_box = None
            return

        if self.inventory_open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.inventory_button_rect.collidepoint(pos):
                self.inventory_open = False
                self.inventory_ui.drag_from_index = None
                return
        if self.inventory_open:
            self.inventory_ui.handle_event(event)
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                return
        elif self.inventory_ui.handle_quickbar(event):
            return
        self.game.ui.handle_event(event, self.game)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.inventory_button_rect.collidepoint(pos):
                self.inventory_open = True
                return
            if self.skill_tree_button_rect.collidepoint(pos):
                self.game.change_state(self.game.states['skill_tree'])
                return
            if self.quest_button_rect.collidepoint(pos):
                self.game.change_state(self.game.states['quest_log'])
                return
        self.interaction.handle_event(event, self.game)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(self.game.states["pause"])


        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(self.game.states["pause"])

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Левая кнопка мыши (атака или рубка)
                scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

                if self.skill_tree_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["skill_tree"])
                elif self.quest_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.game.change_state(self.game.states["quest_log"])
                elif self.inventory_button_rect.collidepoint(scaled_mouse_pos):
                    self.game.music_manager.play_button_click()
                    self.inventory_open = not self.inventory_open

                    # Если игрок атаковал, проверяем рубку дерева

        elif event.type == pygame.MOUSEMOTION:
            scaled_mouse_pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)

            current_hovered = None
            if self.skill_tree_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'skill_tree_button'
            elif self.quest_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'quest_button'
            elif self.inventory_button_rect.collidepoint(scaled_mouse_pos):
                current_hovered = 'inventory_button'

            if current_hovered != self.hovered_button:
                if current_hovered:
                    self.game.music_manager.play_menu_hover()
                self.hovered_button = current_hovered

        self.game.player.handle_event(event)

    # =========================
    # UPDATE
    # =========================
    def update(self):
        dt = self.game.clock.get_time() / 1000

        # обновление UI
        self.game.ui.update(dt)

        # обновление интеракций
        self.interaction.update(self.game, self.objects)
        self.current_interactable = self.interaction.current

        # обновление NPC
        for obj in self.objects:
            if hasattr(obj, "update"):
                obj.update(dt)

        # обновление игрока (БЕЗ камеры, БЕЗ врагов)
        self.game.player.update(
            [self.floor] + self.walls,
            [],
            self.objects,
            dt,
            pygame.Vector2(0, 0),
            self.game
        )
        if self.exiting:
            self.fade_alpha += 300 * dt
            if self.fade_alpha >= 255:
                self.finish_exit()
        # затемнение при входе
        if self.entering:
            self.fade_alpha -= 300 * dt
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.entering = False

        # выход из замка
        if not self.entering and self.game.player.rect.colliderect(self.exit_rect):
            self.start_exit()

    # =========================
    # DRAW
    # =========================
    def finish_exit(self):
        self.game.restore_world_position()
        self.game.change_state(self.game.states['playing'])
        self.game.states['playing'].entering = True
        self.game.states['playing'].fade_alpha = 255
        self.exiting = False
        self.entering = False
        self.fade_alpha = 0

    def draw(self, surface):
        # фон
        surface.blit(self.background, (0, 0))

        # затемнение сцены
        dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 120))
        surface.blit(dark, (0, 0))

        # NPC
        for obj in self.objects:
            obj.draw(surface, pygame.Vector2(0, 0))

        # игрок
        player_surf = pygame.Surface(self.game.player.image.get_size(), pygame.SRCALPHA)
        player_surf.blit(self.game.player.image, (0, 0))
        player_surf.fill((200, 200, 200, 180), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(player_surf, self.game.player.rect.topleft)

        # UI
        if self.message_box:
            self.message_box.draw(surface, self.ui_font)
        self.game.draw_hud(surface)
        self.game.ui.draw(surface)

        # ВСЕГДА
        self.inventory_ui.draw_quickbar(surface)

        self.game.ui.draw(surface)
        if self.game.castle_scene:
            self.game.castle_scene.draw(surface)
            self.game.player.draw(surface, pygame.Vector2(0, 0))

        self.interaction.draw_hint(surface, self.ui_font, self.game.camera.offset)

        if self.inventory_open:
            self.inventory_ui.draw(surface)

        skill_tree_button_color = GRAY if self.hovered_button == 'skill_tree_button' else BLACK
        pygame.draw.rect(surface, skill_tree_button_color, self.skill_tree_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.skill_tree_button_rect, 2, border_radius=10)
        skill_tree_text_rect = self.quest_image.get_rect(center=self.skill_tree_button_rect.center)
        surface.blit(self.quest_image, skill_tree_text_rect)

        quest_button_color = GRAY if self.hovered_button == 'quest_button' else BLACK
        pygame.draw.rect(surface, quest_button_color, self.quest_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.quest_button_rect, 2, border_radius=10)
        quest_text_rect = self.skill_tree_image.get_rect(center=self.quest_button_rect.center)
        surface.blit(self.skill_tree_image, quest_text_rect)

        inv_color = GRAY if self.hovered_button == 'inventory_button' else BLACK
        pygame.draw.rect(surface, inv_color, self.inventory_button_rect, border_radius=2)
        pygame.draw.rect(surface, WHITE, self.inventory_button_rect, 2)
        inv_rect = self.inventory_image.get_rect(center=self.inventory_button_rect.center)
        surface.blit(self.inventory_image, inv_rect)

        # подсказка [E]
        if self.current_interactable:
            text = self.ui_font.render("[E]", True, WHITE)
            text = pygame.transform.scale(
                text,
                (TILE_SIZE // 2, TILE_SIZE // 2)
            )
            pos = self.current_interactable.rect.center
            surface.blit(text, (pos[0] - 10, pos[1] - 40))

        if self.exiting:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, min(255, int(self.fade_alpha))))
            surface.blit(fade, (0, 0))
        if self.entering or self.exiting:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, int(self.fade_alpha)))
            surface.blit(fade, (0, 0))

class EnemyCastleState(GameState):
    def __init__(self, game):
        super().__init__(game)

        self.game = game

        # ===== ФОН =====
        self.background = pygame.image.load(
            KINDOM_BACKGROUND_IMAGE
        ).convert()
        self.background = pygame.transform.scale(
            self.background, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        # ===== UI / INTERACTION =====
        self.ui_font = Font(FONT_PATH, UI_FONT_SIZE)
        self.interaction = InteractionManager()
        self.current_interactable = None

        # ===== FADE =====
        self.entering = True
        self.exiting = False
        self.fade_alpha = 255

        # ===== ПОЛ =====
        self.floor = FakeTile(
            pygame.Rect(0, SCREEN_HEIGHT - 75, SCREEN_WIDTH, 40)
        )

        self.walls = [
            FakeTile(pygame.Rect(0, 0, SCREEN_WIDTH, 40)),
            FakeTile(pygame.Rect(0, 0, 20, SCREEN_HEIGHT)),
            FakeTile(pygame.Rect(SCREEN_WIDTH - 20, 0, 20, SCREEN_HEIGHT)),
        ]

        # ===== ВЫХОД (ЗАКРЫТ ПОКА БОСС ЖИВ) =====
        self.exit_rect = pygame.Rect(0, 0, 45, SCREEN_HEIGHT)
        self.exit_open = False

        # ===== БОСС =====
        self.boss = None
        self.boss_spawned = False

    # =========================
    # ENTER — СПАВН БОССА
    # =========================
    def enter(self):
        self.spawn_boss()

        # позиция игрока при входе
        p = self.game.player
        p.rect.midbottom = (SCREEN_WIDTH // 4, SCREEN_HEIGHT - 75)
        p.pos = pygame.Vector2(p.rect.topleft)
        p.vel_y = 0
        p.on_ground = True

        self.exiting = False
        self.entering = True
        self.fade_alpha = 255

    # =========================
    # СПАВН БОССА
    # =========================
    def spawn_boss(self):
        if self.game.campaign.stage >= 5:
            self.exit_open = True
            return
        if self.boss_spawned:
            return

        boss_x = SCREEN_WIDTH - 300
        boss_y = SCREEN_HEIGHT - 120

        self.boss = BossEnemy(boss_x, boss_y)
        self.boss.rect.bottom = SCREEN_HEIGHT - 75
        self.boss_spawned = True

        # можно усилить босса именно в замке
        self.boss.max_health *= 1.3
        self.boss.current_health = self.boss.max_health

    # =========================
    # UPDATE
    # =========================
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.change_state(self.game.states['pause'])
            return
        if self.game.states['playing'].inventory_ui.handle_quickbar(event):
            return
        self.game.player.handle_event(event)

    def update(self):
        dt = self.game.clock.get_time() / 1000
        self.game.ui.update(dt)
        targets = [self.boss] if self.boss else []
        self.game.player.update([self.floor] + self.walls, targets, [], dt,
                                pygame.Vector2(0, 0), self.game)
        guest = self.game.is_multiplayer and not self.game.is_host
        if self.boss:
            if not guest:
                self.game.player.check_attack_hit(targets, self.game)
                from network import nearest_target
                target = nearest_target(self.game, self.boss.rect, 'enemy_castle')
                self.boss.update(target.rect, [self.floor] + self.walls, dt,
                                 target.on_ground, target, targets)
            if self.boss.dead:
                self.exit_open = True
                if not guest and self.game.campaign.stage < 5:
                    self.game.campaign.stage = 5
                    self.game.boss_defeated = True
                    self.game.player.add_coins(500)
                    self.game.player.gain_exp(500)
        if self.game.player.current_health <= 0:
            self.game.change_state(self.game.states['game_over'])
            return
        if self.exit_open and self.game.player.rect.colliderect(self.exit_rect):
            self.start_exit()
        if self.entering:
            self.fade_alpha = max(0, self.fade_alpha - 300 * dt)
            self.entering = self.fade_alpha > 0
        if self.exiting:
            self.fade_alpha = min(255, self.fade_alpha + 300 * dt)
            if self.fade_alpha >= 255:
                self.finish_exit()

    def start_exit(self):
        if self.exiting:
            return
        self.exiting = True
        self.fade_alpha = 0

    def finish_exit(self):
        self.game.restore_world_position()
        self.exiting = False
        self.game.states['playing'].entering = True
        self.game.states['playing'].fade_alpha = 255
        self.game.change_state(self.game.states['ending'])

    def draw(self, surface):
        surface.blit(self.background, (0, 0))

        # затемнение
        dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 120))
        surface.blit(dark, (0, 0))

        # босс
        if self.boss:
            self.boss.draw(surface, pygame.Vector2(0, 0))

        # игрок
        self.game.player.draw(surface, pygame.Vector2(0, 0))

        from network import draw_players
        draw_players(self.game, surface, pygame.Vector2(), 'enemy_castle')
        # UI
        self.game.draw_hud(surface)
        self.game.states['playing'].inventory_ui.draw_quickbar(surface)
        self.game.ui.draw(surface)

        # замок закрыт
        if not self.exit_open:
            txt = self.ui_font.render("Победи босса, чтобы выйти!", True, RED)
            surface.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 40))

        # fade
        if self.entering or self.exiting:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, int(self.fade_alpha)))
            surface.blit(fade, (0, 0))


class BackgroundManager:
    def __init__(self, game):
        self.game = game
        self.layers_backgrounds = []
        self.layers_clouds = []
        self.layers_details = []
        self.background = None
        self.cloud = None
        self.detail = None
        self.current_biome = None
        self.cloud_layers = []
        self.last_biome_change_x = None
        self.cloud_offset = 0
        self.detail_offset = 0

        self.blood_moon = False
        self.blood_moon_timer = 0.0
        self.blood_moon_alpha = 0.0

        self.blood_moon_image = pygame.image.load(BLOOD_MOON_IMAGE).convert_alpha()

        self.transition_progress_cloud = 0.0
        self.is_transitioning_cloud = True
        self.transition_progress= 0.0
        self.is_transitioning = True
        self.transition_speed = 0.5  # скорость (в секундах)

        self.old_background = None
        self.new_background = None
        self.old_cloud_layers = []
        self.new_cloud_layers = []
        self.old_detail = None
        self.new_detail = None

        self.old_moon = None
        self.new_moon = None
        self.moon_transition = False

        self.weather_event = None
        self.weather_timer = 0

        self.blood_sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.blood_sky.fill((120, 0, 0))

        self.is_transitioning = False

        self.cloud_alpha = 255
        self.cloud_alpha_target = 255

        # ветер
        self.wind_speed = 1.0  # множитель скорости
        self.wind_target = 1.0
        self.wind_timer = 0.0

        self.sun = None
        self.moon = None

        self.last_phase = None

        self.light_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

        self.global_light = 255  # 255 = день, 80 = ночь
        self.target_light = 255

        self.star_lights = []
        self.init_stars()

        self.current = None



        self.set_day_phase("day") # 'day', 'night', 'dawn', 'dusk'

    def reset(self):
        self.layers_backgrounds = []
        self.layers_clouds = []
        self.layers_details = []
        self.background = None
        self.cloud = None
        self.detail = None
        self.current_biome = None
        self.cloud_layers = []
        self.last_biome_change_x = None
        self.cloud_offset = 0
        self.detail_offset = 0

        self.blood_moon = False
        self.blood_moon_timer = 0.0
        self.blood_moon_alpha = 0.0

        self.blood_moon_image = pygame.image.load(BLOOD_MOON_IMAGE).convert_alpha()

        self.transition_progress_cloud = 0.0
        self.is_transitioning_cloud = True
        self.transition_progress= 0.0
        self.is_transitioning = True
        self.transition_speed = 0.5  # скорость (в секундах)

        self.old_background = None
        self.new_background = None
        self.old_cloud_layers = []
        self.new_cloud_layers = []
        self.old_detail = None
        self.new_detail = None

        self.old_moon = None
        self.new_moon = None
        self.moon_transition = False

        self.weather_event = None
        self.weather_timer = 0

        self.blood_sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.blood_sky.fill((120, 0, 0))

        self.is_transitioning = False

        self.cloud_alpha = 255
        self.cloud_alpha_target = 255

        # ветер
        self.wind_speed = 1.0  # множитель скорости
        self.wind_target = 1.0
        self.wind_timer = 0.0

        self.sun = None
        self.moon = None

        self.last_phase = None

        self.light_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

        self.global_light = 255  # 255 = день, 80 = ночь
        self.target_light = 255

        self.star_lights = []
        self.init_stars()



        self.set_day_phase("day") # 'day', 'night', 'dawn', 'dusk'

    def update_blood_moon(self, dt):
        if self.last_phase != "night":
            self.blood_moon = False
            self.blood_moon_alpha = 0
            return

        if not self.blood_moon:
            # очень редкий шанс
            if random.random() < 0.00002:
                self.blood_moon = True
                self.blood_moon_timer = random.uniform(20, 40)
        else:
            self.blood_moon_timer -= dt
            if self.blood_moon_timer <= 0:
                self.blood_moon = False

        # плавная альфа
        target = 255 if self.blood_moon else 0
        self.blood_moon_alpha += (target - self.blood_moon_alpha) * dt * 2

    def load_folder(self, folder, count):
        images = []
        for i in range(1, count + 1):
            img = pygame.image.load(f"{folder}/{i}.png").convert_alpha()
            images.append(img)
        return images

    def update_wind(self, dt):
        self.wind_timer -= dt

        # время смены ветра
        if self.wind_timer <= 0:
            self.wind_timer = random.uniform(5, 15)

            # новое направление и сила
            direction = random.choice([-1, 1])
            strength = random.uniform(0.3, 2.0)

            self.wind_target = direction * strength

        # плавно тянемся к цели
        self.wind_speed += (self.wind_target - self.wind_speed) * dt * 0.5

    def set_day_phase(self, phase):
        if phase == self.last_phase:
            return

        self.last_phase = phase
        if phase == "day":
            self.sun = pygame.image.load(SUN_IMAGE).convert_alpha()
            self.moon = None
            self.layers_backgrounds = self.load_folder(CLASSIC_BACKGROUND_FOLDER, CLASSIC_BACKGROUND_QUANTITY)
            self.background = self.layers_backgrounds[random.randint(0, len(self.layers_backgrounds)-1)].convert_alpha()
            self.layers_clouds = self.load_folder(DAY_CLOUD_FOLDER, DAY_CLOUD_QUANTITY)
            self.cloud = self.layers_clouds[random.randint(0, len(self.layers_clouds)-1)].convert_alpha()
            self.layers_details = self.load_folder(CLASSIC_DETAIL_FOLDER, CLASSIC_DETAIL_QUANTITY)
            self.detail = self.layers_details[random.randint(0, len(self.layers_details)-1)].convert_alpha()

        elif phase == "dusk":
            self.sun = pygame.image.load(SUN_IMAGE).convert_alpha()
            self.moon = None

        elif phase == "night":
            self.moon = pygame.image.load(CLASSIC_MOON_IMAGE).convert_alpha()
            self.sun = None
            self.layers_backgrounds = self.load_folder(NIGHT_BACKGROUND_FOLDER, NIGHT_BACKGROUND_QUANTITY)
            self.background = self.layers_backgrounds[random.randint(0, len(self.layers_backgrounds)-1)].convert_alpha()
            self.layers_clouds = None
            self.cloud = None
            self.layers_details = self.load_folder(NIGHT_DETAIL_FOLDER, NIGHT_DETAIL_QUANTITY)
            self.detail = self.layers_details[random.randint(0, len(self.layers_details)-1)].convert_alpha()

        elif phase == "dawn":
            self.sun = pygame.image.load(SUN_IMAGE).convert_alpha()
            self.moon = None
            self.layers_backgrounds = self.load_folder(CLASSIC_BACKGROUND_FOLDER, CLASSIC_BACKGROUND_QUANTITY)
            self.background = self.layers_backgrounds[random.randint(0, len(self.layers_backgrounds)-1)].convert_alpha()
            self.layers_clouds = self.load_folder(DAY_CLOUD_FOLDER, DAY_CLOUD_QUANTITY)
            self.cloud = self.layers_clouds[random.randint(0, len(self.layers_clouds)-1)].convert_alpha()
            self.layers_details = self.load_folder(CLASSIC_DETAIL_FOLDER, CLASSIC_DETAIL_QUANTITY)
            self.detail = self.layers_details[random.randint(0, len(self.layers_details)-1)].convert_alpha()

        self.cloud_layers = []
        self.old_cloud_layers = self.cloud_layers.copy()
        self.new_cloud_layers = []

        if self.layers_clouds:
            for i in range(2):
                cloud = random.choice(self.layers_clouds)
                speed = 0.1 + i * 0.15
                y = 60 + i * 40

                self.new_cloud_layers.append({
                    "image": cloud,
                    "speed": speed,
                    "offset": random.randint(0, SCREEN_WIDTH),
                    "y": y
                })

        self.transition_progress_cloud = 0.0
        self.is_transitioning_cloud = True

        if phase == "day":
            self.target_light = 255
        elif phase == "dusk":
            self.target_light = 160
        elif phase == "night":
            self.target_light = 80
        elif phase == "dawn":
            self.target_light = 180

        # цель прозрачности облаков
        if phase == "night":
            self.cloud_alpha_target = 0
        else:
            self.cloud_alpha_target = 255

    def update_light(self, dt):
        self.global_light += (self.target_light - self.global_light) * dt * 1.5
        self.global_light = max(40, min(255, self.global_light))

    def init_stars(self):
        self.star_lights.clear()
        for _ in range(80):
            self.star_lights.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT // 2),
                "radius": random.randint(20, 40),
                "base_alpha": random.randint(40, 90),
                "phase": random.random() * math.pi * 2
            })

    def update_weather(self, dt):
        if self.weather_event:
            self.weather_timer -= dt
            if self.weather_timer <= 0:
                self.weather_event = None
            return

        # шанс появления
        if random.random() < 0.0005:
            biome = self.current_biome or "classic"
            self.weather_event = random.choice(BIOME_WEATHER[biome])
            self.weather_timer = random.randint(15, 30)

    def draw_sun_light(self, screen, x, y):
        radius = 350
        for i in range(radius, 0, -20):
            alpha = int(40 * (i / radius))
            pygame.draw.circle(
                self.light_surface,
                (255, 240, 200, alpha),
                (int(x), int(y)),
                i
            )

    def draw_weather(self, screen):
        wind = self.wind_speed * 4

        if self.weather_event == "rain":
            for _ in range(120):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                pygame.draw.line(
                    screen,
                    (120, 120, 255),
                    (x, y),
                    (x + wind, y + 10),
                    1
                )

        elif self.weather_event == "snow":
            for _ in range(90):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                pygame.draw.circle(
                    screen,
                    (255, 255, 255),
                    (int(x + wind), y),
                    2
                )

        elif self.weather_event == "sandstorm":
            for _ in range(140):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                pygame.draw.circle(
                    screen,
                    (210, 180, 120),
                    (int(x + wind * 2), y),
                    1
                )

    def update_cloud_fade(self, dt):
        self.cloud_alpha += (self.cloud_alpha_target - self.cloud_alpha) * dt * 2
        self.cloud_alpha = max(0, min(255, self.cloud_alpha))

    def set_biome(self, biome, player_x=None):
        if biome == self.current_biome:
            return

        self.current_biome = biome


        sound = MUSIC_MENU

        # НОЧЬ — без перехода фона
        if self.last_phase == "night":
            self.old_moon = self.moon
            if biome == "cold":
                self.new_moon = pygame.image.load(COLD_MOON_IMAGE).convert_alpha()
            elif biome == "hot":
                self.new_moon = pygame.image.load(HOT_MOON_IMAGE).convert_alpha()
            else:
                self.new_moon = pygame.image.load(CLASSIC_MOON_IMAGE).convert_alpha()

            self.transition_progress = 0.0
            self.moon_transition = True
            return

        # сохраняем старые
        self.old_background = self.background
        self.old_detail = self.detail

        # загружаем новые
        if biome == "cold":
            bg_folder, bg_q = COLD_BACKGROUND_FOLDER, COLD_BACKGROUND_QUANTITY
            dt_folder, dt_q = COLD_DETAIL_FOLDER, COLD_DETAIL_QUANTITY
        elif biome == "hot":
            bg_folder, bg_q = HOT_BACKGROUND_FOLDER, HOT_BACKGROUND_QUANTITY
            dt_folder, dt_q = HOT_DETAIL_FOLDER, HOT_DETAIL_QUANTITY
        else:
            bg_folder, bg_q = CLASSIC_BACKGROUND_FOLDER, CLASSIC_BACKGROUND_QUANTITY
            dt_folder, dt_q = CLASSIC_DETAIL_FOLDER, CLASSIC_DETAIL_QUANTITY

        self.layers_backgrounds = self.load_folder(bg_folder, bg_q)
        self.layers_details = self.load_folder(dt_folder, dt_q)

        self.new_background = random.choice(self.layers_backgrounds).convert_alpha()
        self.new_detail = random.choice(self.layers_details).convert_alpha()


        self.transition_progress = 0.0
        self.is_transitioning = True

    def update_transition(self, dt):
        if self.is_transitioning:
            self.transition_progress += dt * self.transition_speed
            if self.transition_progress >= 1.0:
                self.transition_progress = 1.0
                self.is_transitioning = False
                self.background = self.new_background
                self.detail = self.new_detail

        if self.moon_transition:
            if self.moon_transition and self.transition_progress >= 1.0:
                self.moon = self.new_moon
                self.old_moon = None
                self.new_moon = None
                self.moon_transition = False

        if self.is_transitioning_cloud:
            self.transition_progress_cloud += dt * self.transition_speed
            if self.transition_progress_cloud >= 1.0:
                self.transition_progress_cloud = 1.0
                self.is_transitioning_cloud = False

    def draw_star_lights(self):
        if self.last_phase != "night":
            return

        for star in self.star_lights:
            star["phase"] += 0.02
            alpha = star["base_alpha"] + math.sin(star["phase"]) * 20
            color = (255, 255, 255, int(alpha))
            if self.weather_event == "blood_moon":
                color = (255, 80, 80, int(alpha * 1.5))
            pygame.draw.circle(
                self.light_surface,
                color,
                (star["x"], star["y"]),
                star["radius"]
            )

    def draw_lighting(self, screen):
        self.light_surface.fill((0, 0, 0, int(255 - self.global_light)))

        self.draw_star_lights()

        screen.blit(self.light_surface, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)

    def draw_sun_or_moon(self, screen, phase, time_ratio):
        radius = 400
        cx = SCREEN_WIDTH // 2
        cy = SCREEN_HEIGHT // 4 * 3

        angle = math.pi * (1 - time_ratio)
        x = cx + math.cos(angle) * radius
        y = cy - math.sin(angle) * radius

        if phase != "night":
            if self.sun:
                body = pygame.transform.scale(
                    self.sun, (SCREEN_WIDTH * 9 // 64, SCREEN_HEIGHT * 16 // 64)
                )
                screen.blit(body, (x, y))

            # солнце ещё видно → луну не рисуем
            if y < SCREEN_HEIGHT:
                return

        if phase == "night":
            if self.moon_transition and self.old_moon and self.new_moon:
                alpha = int(self.transition_progress * 255)

                old = pygame.transform.scale(self.old_moon, (SCREEN_WIDTH * 9 // 64, SCREEN_HEIGHT * 16 // 64))
                new = pygame.transform.scale(self.new_moon, (SCREEN_WIDTH * 9 // 64, SCREEN_HEIGHT * 16 // 64))

                old.set_alpha(255 - alpha)
                new.set_alpha(alpha)

                screen.blit(old, (x, y))
                screen.blit(new, (x, y))
            elif self.moon:
                body = pygame.transform.scale(self.moon, (SCREEN_WIDTH * 9 // 64, SCREEN_HEIGHT * 16 // 64))
                screen.blit(body, (x, y))
                self.draw_sun_light(screen, x + body.get_width() // 2, y + body.get_height() // 2)

            if self.blood_moon_alpha > 5:
                blood = pygame.transform.scale(
                    self.blood_moon_image,
                    (SCREEN_WIDTH * 9 // 64, SCREEN_HEIGHT * 16 // 64)
                )
                blood.set_alpha(int(self.blood_moon_alpha))
                screen.blit(blood, (x, y))

    def update_clouds(self):
        for layer in self.cloud_layers:
            layer["offset"] -= layer["speed"] * self.wind_speed

            if layer["offset"] <= -SCREEN_WIDTH:
                layer["offset"] += SCREEN_WIDTH
            elif layer["offset"] >= SCREEN_WIDTH:
                layer["offset"] -= SCREEN_WIDTH

    def draw_clouds(self, screen):
        if self.is_transitioning_cloud:
            alpha = int(self.transition_progress_cloud * 255)

            for layer in self.old_cloud_layers:
                img = layer["image"].copy()
                img.set_alpha(int(self.cloud_alpha))
                for i in range(-2, 5):
                    x = i * img.get_width() + layer["offset"]
                    screen.blit(img, (x, layer["y"]))

            for layer in self.new_cloud_layers:
                img = layer["image"].copy()
                img.set_alpha(int(self.cloud_alpha))
                for i in range(-2, 5):
                    x = i * img.get_width() + layer["offset"]
                    screen.blit(img, (x, layer["y"]))
        else:
            self.cloud_layers = self.new_cloud_layers
            for layer in self.cloud_layers:
                img = layer["image"]
                for i in range(-2, 5):
                    x = i * img.get_width() + layer["offset"]
                    screen.blit(img, (x, layer["y"]))
    def draw_details(self, screen, camera_x):
        speed = -0.1
        offset = (-camera_x * speed) % SCREEN_WIDTH

        for i in range(-1, 3):
            x = i * SCREEN_WIDTH + offset
            y = 0

            if self.is_transitioning and self.old_detail:
                old_d = pygame.transform.scale(self.old_detail, (SCREEN_WIDTH, SCREEN_HEIGHT))
                new_d = pygame.transform.scale(self.new_detail, (SCREEN_WIDTH, SCREEN_HEIGHT))

                alpha = int(self.transition_progress * 255)
                new_d.set_alpha(alpha)
                old_d.set_alpha(255 - alpha)

                screen.blit(old_d, (x, y))
                screen.blit(new_d, (x, y))
            else:
                img = pygame.transform.scale(self.detail, (SCREEN_WIDTH, SCREEN_HEIGHT))
                screen.blit(img, (x, y))

    def draw_background(self, screen, camera_x):
        if not self.background:
            return

        x = -camera_x * 0.2

        if self.is_transitioning and self.old_background:
            old_bg = pygame.transform.scale(self.old_background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            new_bg = pygame.transform.scale(self.new_background, (SCREEN_WIDTH, SCREEN_HEIGHT))

            alpha = int(self.transition_progress * 255)

            new_bg.set_alpha(alpha)
            old_bg.set_alpha(255 - alpha)

            screen.blit(old_bg, (x, 0))
            screen.blit(new_bg, (x, 0))
        else:
            bg = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            screen.blit(bg, (x, 0))

        if self.blood_moon_alpha > 5 and self.last_phase == "night":
            self.blood_sky.set_alpha(int(self.blood_moon_alpha * 0.4))
            screen.blit(self.blood_sky, (0, 0))
class FakeTile:
    def __init__(self, rect):
        self.rect = rect
        self.tile_type = "grass"

#СИНЕРГИЯ
class FormHooks:
    def on_enter(self, player): pass
    def on_exit(self, player): pass

    def on_skill_unlock(self, skill, player): pass
    def modify_skill_effect(self, skill, effect, player):
        return effect

    def on_damage_dealt(self, amount, target, player):
        return amount

    def on_damage_taken(self, amount, source, player):
        return amount

    def update(self, dt, player): pass

class FormSynergy:
    def __init__(self, id, description, apply_fn):
        self.id = id
        self.description = description
        self.apply = apply_fn

class Form:
    def __init__(self, id, name, color, hooks, synergies):
        self.id = id
        self.name = name
        self.color = color
        self.hooks = hooks
        self.synergies = synergies


class FormSynergySystem:
    def __init__(self, player):
        self.player = player
        self.current_form = None

    def set_form(self, form):
        if self.current_form:
            self.current_form.hooks.on_exit(self.player)

        self.current_form = form

        if form:
            form.hooks.on_enter(self.player)

    def clear_form(self):
        if self.current_form:
            self.current_form.hooks.on_exit(self.player)
        self.current_form = None

    # 🔓 перехват прокачки навыка
    def on_skill_unlock(self, skill):
        if self.current_form:
            self.current_form.hooks.on_skill_unlock(skill, self.player)

    # 🎯 перехват эффекта навыка
    def modify_skill_effect(self, skill, effect):
        if self.current_form:
            return self.current_form.hooks.modify_skill_effect(
                skill, effect, self.player
            )
        return effect

    # ⚔️ урон
    def on_damage_dealt(self, amount, target):
        if self.current_form:
            return self.current_form.hooks.on_damage_dealt(
                amount, target, self.player
            )
        return amount

    def on_damage_taken(self, amount, source):
        if self.current_form:
            return self.current_form.hooks.on_damage_taken(
                amount, source, self.player
            )
        return amount

    def update(self, dt):
        if self.current_form:
            self.current_form.hooks.update(dt, self.player)


class BerserkHooks(FormHooks):
    def on_enter(self, player):
        player.berserk = True
        player.damage_multiplier = 1.4

    def on_exit(self, player):
        player.berserk = False
        player.damage_multiplier = 1.0

    def modify_skill_effect(self, skill, effect, player):
        def wrapped_effect(p):
            missing_hp = 1 - (p.current_health / p.max_health)
            bonus = 1 + missing_hp * 1.2
            effect(p)
            p.temp_damage_bonus = bonus
        return wrapped_effect

    def on_damage_dealt(self, amount, target, player):
        return amount * player.damage_multiplier


class BastionHooks(FormHooks):
    def on_damage_taken(self, amount, source, player):
        reduced = amount * 0.7
        player.regen_timer = 2.5
        return reduced

    def update(self, dt, player):
        if getattr(player, "regen_timer", 0) > 0:
            player.regen_timer -= dt
            player.current_health += 10 * dt
'''
В Player:
self.form_system = FormSynergySystem(self)

При активации формы:
player.form_system.set_form(BERSERK_FORM)

В Skill.unlock:
player.form_system.on_skill_unlock(self)

При применении эффекта:
skill.effect = player.form_system.modify_skill_effect(skill, skill.effect)
'''

#ДЕРЕВО НАВЫКОВ
class TreeCamera:
    def __init__(self):
        self.offset = pygame.Vector2(0, 0)
        self.zoom = 1.0

    def clamp(self):
        self.offset.x = max(-1000, min(1000, self.offset.x))
        self.offset.y = max(-1000, min(1000, self.offset.y))
        self.zoom = max(0.5, min(2.0, self.zoom))
class LightParticle:
    def __init__(self, world_pos):
        self.world_pos = pygame.Vector2(world_pos)
        self.vel = pygame.Vector2(
            random.uniform(-8, 8),
            random.uniform(-20, -5)
        )
        self.life = random.uniform(0.6, 1.2)
        self.radius = random.randint(1, 2)

    def update(self, dt):
        self.life -= dt
        self.world_pos += self.vel * dt
        self.vel *= 0.94

    def draw(self, surface, camera):
        if self.life <= 0:
            return

        screen_pos = (self.world_pos - camera.offset) * camera.zoom
        alpha = int(160 * self.life)

        s = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(
            s,
            (255, 255, 255, alpha),
            (5, 5),
            self.radius
        )
        surface.blit(s, screen_pos - pygame.Vector2(5, 5))


class SkillBranch:
    def __init__(self, a, b):
        self.a = a
        self.b = b
        self.progress = 0.0
        self.active = False
        self.color_a = SKILL_COLORS.get(a.skill_type, (200, 200, 220))
        self.color_b = SKILL_COLORS.get(b.skill_type, (200, 200, 220))
        self.big = 10

        self.layers = []
        for i in range(random.randint(3, 5)):
            self.layers.append({
                "offset": random.uniform(-6, 6),
                "curve": random.uniform(4, 10)
            })

    def start_grow(self):
        self.active = True
        self.progress = 0.0
        self.layers.append({
            "offset": random.uniform(-self.big, self.big),
            "curve": random.uniform(self.big, self.big)
        })
        self.big += 2

    def update(self, dt):
        if not self.active:
            return

        self.progress += dt * 0.8
        if self.progress >= 1:
            self.progress = 1
            self.active = False
class ScreenCrack:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.branches = []

        for _ in range(random.randint(4, 7)):
            angle = random.uniform(0, math.pi * 2)
            self.branches.append({
                "angle": angle,
                "length": random.randint(60, 120),
                "jagged": random.uniform(0.2, 0.5)
            })

    def draw(self, surface, phase):
        for b in self.branches:
            max_len = b["length"] * phase
            direction = pygame.Vector2(
                math.cos(b["angle"]),
                math.sin(b["angle"])
            )

            points = [self.pos]
            steps = max(2, int(max_len / 10))

            for i in range(1, steps):
                offset = pygame.Vector2(
                    random.uniform(-4, 4),
                    random.uniform(-4, 4)
                ) * b["jagged"]

                points.append(
                    self.pos + direction * (i * 10) + offset
                )

            # 🔴 ТЁМНАЯ ТРЕЩИНА
            pygame.draw.lines(
                surface,
                (10, 10, 15),
                False,
                points,
                4
            )

            # ⚪ СВЕТЛЫЕ КРАЯ СКОЛА
            pygame.draw.lines(
                surface,
                (220, 220, 220, 120),
                False,
                points,
                2
            )

            # ✨ СЛАБОЕ СВЕЧЕНИЕ
            for i in range(1, len(points)):
                pygame.draw.line(
                    surface,
                    (255, 255, 255, 25),
                    points[i - 1],
                    points[i],
                    6
                )


class Skill:
    def __init__(
        self,
        id,
        name,
        description,
        pos,
        cost=1,
        requires=None,
        effect=None,
        max_level=1,
        is_final=False,
        skill_type="neutral",
        is_start=False,
    ):
        self.id = id
        self.name = name
        self.description = description
        self.pos = pygame.Vector2(pos)
        self.cost = cost
        self.requires = requires or []
        self.effect = effect
        self.level = 0
        self.max_level = max_level
        self.is_final = is_final
        self.is_start = is_start
        self.grow = 0.0
        self.growing = False
        self.choice_group = None
        self.disabled = False
        # "defence", "agility", "form", "ultimate"
        self.skill_type = skill_type

    def start_grow(self):
        self.growing = True

    def unlocked(self):
        return self.level > 0

    def can_unlock(self, player, unlocked_skills):
        return (
            player.skill_points >= self.cost and
            all(r in unlocked_skills for r in self.requires) and
            self.level < self.max_level
        )

    def unlock(self, player, all_skills):
        self.level += 1
        player.skill_points -= self.cost
        if self.effect:
            self.effect(player)

        if self.choice_group:
            for s in all_skills.values():
                if s.choice_group == self.choice_group and s != self:
                    s.disabled = True

class DagorTree:
    def skill_tree(self):
        return [
            # ─── CORE ─────────────────────────────
            Skill(
                "core_1", "Крепкое тело", "+50 HP",
                (400, 500), is_start=True,
                effect=lambda p: setattr(p, "max_health", p.max_health + 50)
            ),
            Skill(
                "dagor_stamina", "Выносливость", "+20 стамины",
                (400, 400), requires=["core_1"],
                effect=lambda p: setattr(p, "max_stamina", p.max_stamina + 20)
            ),

            # ─── OFFENCE ──────────────────────────
            Skill(
                "dagor_bleed", "Кровоточащие удары", "Атаки накладывают bleed",
                (320, 340), requires=["dagor_stamina"],
                effect=lambda p: setattr(p, "bleed_attacks", True)
            ),
            Skill(
                "dagor_execute", "Добивание", "x2 урон по врагам <30% HP",
                (260, 280), requires=["dagor_bleed"]
            ),

            # ─── DEFENCE ──────────────────────────
            Skill(
                "dagor_block", "Мастер блока", "Улучшенный блок",
                (480, 340), requires=["dagor_stamina"]
            ),
            Skill(
                "dagor_parry", "Парирование", "Идеальный блок отражает урон",
                (540, 280), requires=["dagor_block"]
            ),

            # ─── SYNERGY ──────────────────────────
            Skill(
                "dagor_rage", "Ярость", "Урон растёт при потере HP",
                (400, 300), requires=["dagor_bleed", "dagor_block"],
                effect=lambda p: setattr(p, "rage_scaling", True)
            ),

            # ─── FORMS ────────────────────────────
            Skill(
                "form_berserk", "Берсерк", "Ярость вместо защиты",
                (400, 180), requires=["dagor_rage"],
                skill_type="form", cost=3, is_final=True,
                effect=lambda p: p.unlock_form("berserk")
            ),
            Skill(
                "form_butcher", "Мясник", "Убийства взрывают врагов",
                (280, 180), requires=["dagor_execute"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("butcher")
            ),
            Skill(
                "form_gladiator", "Гладиатор", "Бонусы в дуэлях",
                (520, 180), requires=["dagor_parry"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("gladiator")
            ),
        ]


class MickeyeTree:
    def skill_tree(self):
        return [
            # ─── CORE ─────────────────────────────
            Skill(
                "core_1", "Лёгкие шаги", "+15% скорость",
                (400, 500),  is_start=True,
                effect=lambda p: setattr(p, "speed", p.speed * 1.15)
            ),

            Skill(
                "mic_stamina", "Контроль дыхания", "-20% расход стамины",
                (400, 400), requires=["core_1"]
            ),

            # ─── OFFENCE ──────────────────────────
            Skill(
                "mic_backstab", "Удар в спину", "x2 урон со спины",
                (300, 340), requires=["mic_stamina"]
            ),
            Skill(
                "mic_poison", "Яд", "Атаки накладывают яд",
                (260, 280), requires=["mic_backstab"]
            ),

            # ─── CONTROL ──────────────────────────
            Skill(
                "mic_smoke", "Дымовая бомба", "Враги теряют цель",
                (500, 340), requires=["mic_stamina"]
            ),
            Skill(
                "mic_evade", "Идеальный уворот", "Уворот даёт неуязвимость",
                (540, 280), requires=["mic_smoke"]
            ),

            # ─── SYNERGY ──────────────────────────
            Skill(
                "mic_flow", "Поток", "Каждое убийство ускоряет",
                (400, 300), requires=["mic_poison", "mic_evade"]
            ),

            # ─── FORMS ────────────────────────────
            Skill(
                "form_shadow", "Тень", "Ты исчезаешь при увороте",
                (400, 180), requires=["mic_flow"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("shadow")
            ),
            Skill(
                "form_assassin", "Ассасин", "Добивания без кулдауна",
                (280, 180), requires=["mic_poison"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("assassin")
            ),
            Skill(
                "form_dancer", "Танцор клинков", "Комбо не сбрасываются",
                (520, 180), requires=["mic_evade"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("blade_dancer")
            ),
        ]

class MagicianTree:
    def skill_tree(self):
        return [
            # ─── CORE ─────────────────────────────
            Skill(
                "core_1", "Источник маны", "+50 маны",
                (400, 500), is_start=True,
                effect=lambda p: setattr(p, "max_mana", p.max_mana + 50)
            ),

            Skill(
                "mag_regen", "Поток энергии", "Реген маны в бою",
                (400, 400), requires=["core_1"]
            ),

            # ─── OFFENCE ──────────────────────────
            Skill(
                "mag_burn", "Ожог", "Заклинания поджигают",
                (300, 340), requires=["mag_regen"]
            ),
            Skill(
                "mag_chain", "Цепная молния", "Заклинания бьют по цепи",
                (260, 280), requires=["mag_burn"]
            ),

            # ─── CONTROL ──────────────────────────
            Skill(
                "mag_root", "Корни", "Заклинания удерживают",
                (500, 340), requires=["mag_regen"]
            ),
            Skill(
                "mag_freeze", "Заморозка", "Контроль сильнее",
                (540, 280), requires=["mag_root"]
            ),

            # ─── SYNERGY ──────────────────────────
            Skill(
                "mag_overflow", "Переполнение", "Лишняя мана усиливает урон",
                (400, 300), requires=["mag_chain", "mag_freeze"]
            ),

            # ─── FORMS ────────────────────────────
            Skill(
                "form_archmage", "Архимаг", "Нет кулдаунов",
                (400, 180), requires=["mag_overflow"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("archmage")
            ),
            Skill(
                "form_lich", "Лич", "HP заменяется маной",
                (280, 180), requires=["mag_chain"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("lich")
            ),
            Skill(
                "form_elemental", "Элементалист", "Стихии комбинируются",
                (520, 180), requires=["mag_freeze"],
                skill_type="form", cost=3,
                effect=lambda p: p.unlock_form("elementalist")
            ),
        ]


class ActiveSkill:
    def __init__(self, id, key, cooldown, mana_cost, effect):
        self.id = id
        self.key = key
        self.cooldown = cooldown
        self.mana_cost = mana_cost
        self.effect = effect
        self.timer = 0


    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt

    def can_cast(self, player):
        return self.timer <= 0 and player.current_mana >= self.mana_cost

    def cast(self, player):
        player.current_mana -= self.mana_cost
        self.timer = self.cooldown
        self.effect(player)

class AbsorbParticle:
    def __init__(self, center, color):
        self.center = pygame.Vector2(center)
        self.pos = self.center + pygame.Vector2(
            random.uniform(-5000, 5000),
            random.uniform(-5000, 5000)
        )
        self.vel = pygame.Vector2(
            random.uniform(-20, 20),
            random.uniform(-20, 20)
        )
        self.cursor_offset = pygame.Vector2(
            random.uniform(-80, 80),
            random.uniform(-80, 80)
        )

        self.target = None
        self.life = random.uniform(0.6, 1.0)
        self.state = "idle"  # idle → absorb → explode
        self.color = color
        self.wander_angle = random.uniform(0, math.pi * 2)
        self.wander_speed = random.uniform(0.5, 1.5)

    def follow_cursor(self, cursor_pos):
        self.target = pygame.Vector2(cursor_pos) + self.cursor_offset
        self.state = "cursor"

    def attract(self, target):
        self.target = pygame.Vector2(target)
        self.state = "absorb"

    def explode(self):
        self.target = None
        self.vel = pygame.Vector2(
            random.uniform(-10000, 10000),
            random.uniform(-10000, 10000)
        )
        self.state = "idle"

    def update(self, dt):
        if self.state == "idle":
            # мягкий дрейф
            self.wander_angle += dt * self.wander_speed

            drift = pygame.Vector2(
                math.cos(self.wander_angle),
                math.sin(self.wander_angle)
            )

            self.vel += drift * 6 * dt

            # слабое возвращение к центру (НЕ В КУЧУ)
            to_center = self.center - self.pos
            self.vel += to_center * 0.015 * dt

            self.pos += self.vel * dt
            self.vel *= 0.92



        elif self.state == "absorb":
            direction = self.target - self.pos
            dist = direction.length()
            if dist > 0:
                desired = direction.normalize() * min(1200, dist * 6)
                self.vel += (desired - self.vel) * 0.25
            self.pos += self.vel * dt
            self.vel *= 0.85
            if dist < 6:
                self.pos = self.target
                self.vel *= 0
                self.state = "arrived"


    def draw(self, surface, camera):
        screen = (self.pos - camera.offset) * camera.zoom
        alpha = 180 if self.state == "idle" else 255
        color = (*self.color, alpha)
        pygame.draw.circle(surface, color, screen, 2)


from skill_tree import SkillTreeState
