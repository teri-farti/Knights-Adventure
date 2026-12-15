from localization import Font, t as tr, UserText, fit_image
import pygame
from settings import FONT_PATH, SCREEN_WIDTH, SCREEN_HEIGHT


class EndingState:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 24)
        self.title_font = Font(FONT_PATH, 42)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        campaign = self.game.campaign
        if campaign.stage < 6:
            if self.game.is_multiplayer and not self.game.is_host:
                return
            if event.key in (pygame.K_1, pygame.K_2):
                campaign.ending = 'destroy' if event.key == pygame.K_1 else 'guard'
                campaign.stage = 6
                self.game.save_current_game()
        elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.game.close_network()
            self.game.change_state(self.game.states['main_menu'])

    def update(self):
        pass

    def draw(self, surface):
        surface.fill((13, 19, 32))
        c = self.game.campaign
        title = 'Рассвет королевства' if c.stage >= 6 else 'Последний звон'
        image = self.title_font.render(title, True, (235, 206, 135))
        surface.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, 130)))
        if c.stage < 6:
            lines = ['Хранитель пал. За его троном колокол ещё хранит чужие голоса.',
                     'Печать можно разбить — или оставить под защитой нового ордена.',
                     '', '1 — Разрушить печать. Магия тьмы покинет эти земли.',
                     '2 — Сохранить печать. Стать её новым хранителем.']
            if self.game.is_multiplayer and not self.game.is_host:
                lines = ['Предводитель отряда выбирает судьбу печати.']
        else:
            lines = (['Колокол расколот. Пленённые голоса обрели свободу.',
                      'На тракт вернулись путники. Король встречает первый мирный рассвет.']
                     if c.ending == 'destroy' else
                     ['Вы основали орден хранителей и приняли силу печати.',
                      'Ворота замка открыты всем. Теперь королевство защищает ваша клятва.'])
            lines += ['', 'Спасибо за прохождение Knights Adventure!',
                      'Прогресс сохранён. Enter — главное меню.']
        for index, line in enumerate(lines):
            image = self.font.render(line, True, (220, 226, 237))
            surface.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, 245 + index * 45)))
