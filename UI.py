from localization import Font, t as tr, UserText, fit_image
#UI.py
import pygame

from effects import *
from settings import *
import math
import random
from item import Item
from objects import *

class UIManager:
    def __init__(self):
        self.current_window = None
        self.cooldown = 0

    def open(self, window):
        if self.cooldown > 0:
            return
        self.current_window = window
        self.cooldown = 0.25

    def update(self, dt):
        if self.cooldown > 0:
            self.cooldown -= dt
        if self.current_window:
            self.current_window.update(dt)

    def close(self):
        self.current_window = None

    def handle_event(self, event, game):
        if self.current_window:
            self.current_window.handle_event(event, game)

    def draw(self, surface):
        if self.current_window:
            self.current_window.draw(surface)

class UIWindow:
    def __init__(self, title):
        self.title = title
        self.alpha = 0
        self.opening = True

    def update(self, dt):
        if self.opening and self.alpha < 255:
            self.alpha += dt * 500

    def handle_event(self, event, game):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            game.ui.close()

    def draw_panel(self, surface, rect):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel.fill((20, 20, 20, min(200, int(self.alpha))))
        surface.blit(panel, rect.topleft)

    def draw(self, surface):
        pass


class ShopUI(UIWindow):
    def __init__(self, title, items):
        super().__init__(title)
        self.title = title
        aliases = {'hp_potion': 'health_potion', 'old_sword': 'wooden_sword'}
        supported = {'hp_up', 'mana_up', 'stamina_up', 'sword_1', 'armor_1'}
        self.items = []
        for item in items:
            item = dict(item)
            item['id'] = aliases.get(item['id'], item['id'])
            if item['id'] in ITEM_DATA or item['id'] in supported:
                if item['id'] in ('health_potion', 'mana_potion'):
                    item['price'] = min(50, item['price'])
                self.items.append(item)
        self.selected = 0
        self.font = Font(FONT_PATH, UI_FONT_SIZE + 4)
        self.can_buy = True
        self.buy_delay = 0.3
        self.buy_timer = 0

    def handle_event(self, event, game):
        super().handle_event(event, game)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                game.ui.close()

            elif event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.items)

            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.items)

            elif event.key == pygame.K_e and self.can_buy:
                self.buy(game.player)
                self.can_buy = False
                self.buy_timer = 0

    def buy(self, player):
        if not self.items:
            return False
        item = self.items[self.selected]
        if player.coins < item['price']:
            return False
        if item['id'] in ITEM_DATA:
            if not player.game.player_inventory.add_item(item['id']):
                return False
        else:
            self.apply_effect(item['id'], player)
        player.coins -= item['price']
        return True

    def apply_effect(self, effect_id, player):
        if effect_id == "hp_up":
            player.max_health += 20
            player.current_health += 20

        elif effect_id == "mana_up":
            player.max_mana += 20
            player.current_mana += 20

        elif effect_id == "stamina_up":
            player.max_stamina += 20
            player.current_stamina += 20

        elif effect_id == "sword_1":
            player.attack_class_damage += 10
            player.attacks_damage = {i: factor * player.attack_class_damage for i, factor in ((1, 1), (2, 3), (3, 5))}

        elif effect_id == "armor_1":
            player.max_health += 30

    def update(self, dt):
        if not self.can_buy:
            self.buy_timer += dt
            if self.buy_timer >= self.buy_delay:
                self.can_buy = True

    def draw(self, surface):
        rect = pygame.Rect(100, SCREEN_HEIGHT - 600, SCREEN_WIDTH // 3, SCREEN_HEIGHT // 4 * 3)

        pygame.draw.rect(surface, (0, 0, 0), rect)
        pygame.draw.rect(surface, WHITE, rect, 3)

        title_text = self.font.render(self.title, True, WHITE)
        surface.blit(title_text, (rect.x + 20, rect.y + 15))

        y = rect.y + 60

        for i, item in enumerate(self.items):
            color = (255, 255, 0) if i == self.selected else WHITE
            text = f"{item['name']} — {item['price']} золота"
            render = self.font.render(text, True, color)
            surface.blit(render, (rect.x + 40, y))
            y += 32

        hint = self.font.render("[E] купить   [Q] выйти", True, WHITE)
        surface.blit(hint, (rect.x + 20, rect.bottom - 35))




class DialogUI:
    def __init__(self, lines):
        self.lines = lines
        self.index = 0

        self.char_index = 0
        self.text_speed = 0.03
        self.timer = 0

        self.font = Font(FONT_PATH, UI_FONT_SIZE + 6)

        self.can_advance = True
        self.advance_delay = 0.25
        self.advance_timer = 0
        self.just_opened = True

    def handle_event(self, event, game):
        if self.just_opened:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            if self.char_index < len(tr(self.lines[self.index])):
                self.char_index = len(tr(self.lines[self.index]))
                return

            if self.can_advance:
                self.index += 1
                self.char_index = 0
                self.timer = 0
                self.can_advance = False
                self.advance_timer = 0

                if self.index >= len(self.lines):
                    game.ui.close()

    def update(self, dt):
        if self.just_opened:
            self.just_opened = False
            return
        if self.index < len(self.lines):
            if self.char_index < len(tr(self.lines[self.index])):
                self.timer += dt
                if self.timer >= self.text_speed:
                    self.timer = 0
                    self.char_index += 1

        if not self.can_advance:
            self.advance_timer += dt
            if self.advance_timer >= self.advance_delay:
                self.can_advance = True

    def draw(self, surface):
        rect = pygame.Rect(100, SCREEN_HEIGHT - 220, SCREEN_WIDTH - 200, 160)

        pygame.draw.rect(surface, (0, 0, 0), rect)
        pygame.draw.rect(surface, WHITE, rect, 3)

        text = tr(self.lines[self.index])[:self.char_index]
        render = self.font.render(text, True, WHITE)
        surface.blit(render, (rect.x + 20, rect.y + 30))




class DialogChoiceUI:
    def __init__(self, lines, choices):
        self.lines = lines
        self.choices = choices

        self.index = 0
        self.selected = 0

        self.char_index = 0
        self.text_speed = 0.03
        self.timer = 0

        self.can_advance = True
        self.advance_delay = 0.25
        self.advance_timer = 0
        self.just_opened = True

        self.font = Font(FONT_PATH, UI_FONT_SIZE + 6)

    def handle_event(self, event, game):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_e, pygame.K_RETURN):
            if self.char_index < len(tr(self.lines[self.index])):
                self.char_index = len(tr(self.lines[self.index]))
                return

            if self.index < len(self.lines) - 1:
                if self.can_advance:
                    self.index += 1
                    self.char_index = 0
                    self.timer = 0
                    self.can_advance = False
                    self.advance_timer = 0
                return

            label, action = self.choices[self.selected]
            game.ui.close()
            if action:
                action(game)
            return

        if self.index == len(self.lines) - 1 and self.char_index >= len(tr(self.lines[self.index])):
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.choices)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.choices)

    def update(self, dt):
        if self.just_opened:
            self.just_opened = False
            return
        if self.char_index < len(tr(self.lines[self.index])):
            self.timer += dt
            if self.timer >= self.text_speed:
                self.timer = 0
                self.char_index += 1

        if not self.can_advance:
            self.advance_timer += dt
            if self.advance_timer >= self.advance_delay:
                self.can_advance = True

    def draw(self, surface):
        rect = pygame.Rect(100, SCREEN_HEIGHT - 260, SCREEN_WIDTH - 200, 220)

        pygame.draw.rect(surface, (0, 0, 0), rect)
        pygame.draw.rect(surface, WHITE, rect, 3)

        text = tr(self.lines[self.index])[:self.char_index]
        render = self.font.render(text, True, WHITE)
        surface.blit(render, (rect.x + 20, rect.y + 30))

        if self.index == len(self.lines) - 1 and self.char_index >= len(tr(self.lines[self.index])):
            y = rect.y + 90
            for i, (label, _) in enumerate(self.choices):
                color = (255, 255, 0) if i == self.selected else WHITE
                choice_image = self.font.render(label, True, color)
                surface.blit(choice_image, (rect.x + 40, y))
                y += 32
