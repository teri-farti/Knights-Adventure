"""Inventory and save management screens, in logical screen coordinates."""
import pygame
from settings import FONT_PATH, SCREEN_WIDTH, SCREEN_HEIGHT, ITEM_DATA, MENU_BACKGROUND_IMAGE, WHITE, BLACK, GRAY
from assets_cache import load_image
from game_data import list_save_files, delete_save
from localization import Font, t as tr, UserText, get_language, fit_image


def label(surface, font, text, pos, color=(225, 228, 238)):
    surface.blit(font.render(text if isinstance(text, UserText) else str(text), True, color), pos)


def button(surface, font, rect, text, danger=False):
    pygame.draw.rect(surface, (78, 35, 44) if danger else (34, 48, 69), rect, border_radius=8)
    pygame.draw.rect(surface, (175, 90, 90) if danger else (104, 132, 163), rect, 1, border_radius=8)
    image = font.render(text, True, (238, 231, 210))
    surface.blit(image, image.get_rect(center=rect.center))


class SaveMenu:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 19)
        self.title_font = Font(FONT_PATH, 48)
        self.background_image = pygame.transform.scale(load_image(MENU_BACKGROUND_IMAGE), (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.hovered = None
        self.save_files = list_save_files()
        self.scroll = 0
        self.pending_delete = None
        self.error = ''
        self.back_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 635, 200, 50)
        self.buttons = []

    def rows(self):
        result = []
        for i, name in enumerate(self.save_files[self.scroll:self.scroll + 6]):
            result.append((name, pygame.Rect(90, 130 + i * 76, 860, 62),
                           pygame.Rect(970, 140 + i * 76, 210, 42)))
        return result

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            hovered = 'back' if self.back_button_rect.collidepoint(pos) else None
            for name, row, delete in self.rows():
                if row.collidepoint(pos):
                    hovered = name
                if delete.collidepoint(pos):
                    hovered = ('delete', name)
            if hovered != self.hovered and hovered:
                self.game.music_manager.play_menu_hover()
            self.hovered = hovered
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.pending_delete:
                self.pending_delete = None
            else:
                self.game.change_state(self.game.previous_state)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(max(0, len(self.save_files) - 6), self.scroll - event.y))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.back_button_rect.collidepoint(pos):
                self.game.change_state(self.game.previous_state)
                return
            for name, row, delete in self.rows():
                if delete.collidepoint(pos):
                    if self.pending_delete == name:
                        try:
                            delete_save(name)
                            self.pending_delete = None
                            self.update()
                        except OSError:
                            self.error = 'Не удалось удалить файл. Возможно, он открыт другой программой.'
                    else:
                        self.pending_delete = name
                    return
                if row.collidepoint(pos):
                    try:
                        if not self.game.load_existing_game(name):
                            self.error = 'Сохранение повреждено или имеет неизвестный формат.'
                    except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
                        self.error = 'Не удалось загрузить сохранение.'
                    return
            self.pending_delete = None

    def update(self):
        self.save_files = list_save_files()
        self.scroll = min(self.scroll, max(0, len(self.save_files) - 6))

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        title = self.title_font.render('СОХРАНЕНИЯ', True, WHITE)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 65)))
        subtitle = self.font.render('Выберите мир или автосохранение • Колесо мыши — список', True, WHITE)
        surface.blit(subtitle, subtitle.get_rect(center=(SCREEN_WIDTH // 2, 107)))
        for name, row, delete in self.rows():
            pygame.draw.rect(surface, GRAY if self.hovered == name else BLACK, row, border_radius=10)
            pygame.draw.rect(surface, WHITE, row, 2, border_radius=10)
            text = self.font.render(UserText(name), True, WHITE)
            surface.blit(text, (row.x + 18, row.y + 12), area=pygame.Rect(0, 0, row.width - 35, 25))
            caption = 'Автосохранение' if name.endswith('_autosave') else 'Ручное сохранение'
            label(surface, self.font, caption, (row.x + 18, row.y + 36), (210, 210, 210))
            self.draw_menu_button(surface, delete, 'Подтвердить?' if self.pending_delete == name else 'Удалить', self.hovered == ('delete', name))
        if not self.save_files:
            label(surface, self.font, 'Сохранений пока нет.', (90, 200))
        self.draw_menu_button(surface, self.back_button_rect, 'Назад', self.hovered == 'back')
        hint = self.error or ('Нажмите «Подтвердить?» для удаления. Esc — отмена.' if self.pending_delete else '')
        hint_image = fit_image(self.font.render(hint, True, WHITE), SCREEN_WIDTH - 100)
        surface.blit(hint_image, hint_image.get_rect(center=(SCREEN_WIDTH // 2, 605)))

    def draw_menu_button(self, surface, rect, text, hovered=False):
        pygame.draw.rect(surface, GRAY if hovered else BLACK, rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)
        image = fit_image(self.font.render(text, True, WHITE), rect.width - 20)
        surface.blit(image, image.get_rect(center=rect.center))


class SettingsMenu:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 24)
        self.title_font = Font(FONT_PATH, 48)
        self.small = Font(FONT_PATH, 19)
        self.background_image = pygame.transform.scale(load_image(MENU_BACKGROUND_IMAGE), (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.language_rects = {'ru': pygame.Rect(410, 195, 220, 48), 'en': pygame.Rect(650, 195, 220, 48)}
        self.volume_rects = [pygame.Rect(410, 285, 460, 48), pygame.Rect(410, 350, 460, 48)]
        self.back_button_rect = pygame.Rect(540, 625, 200, 50)
        self.error = ''

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.change_state(self.game.previous_state)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
            pos = event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y
            for language, rect in self.language_rects.items():
                if rect.collidepoint(pos):
                    try:
                        self.game.set_language(language)
                        self.error = ''
                        self.game.music_manager.play_button_click()
                    except OSError:
                        self.error = 'Не удалось сохранить настройки.'
                    return
            step = .1 if event.button == 1 else -.1
            manager = self.game.music_manager
            if self.volume_rects[0].collidepoint(pos):
                manager.set_music_volume(max(0, min(1, manager.music_volume + step)))
            elif self.volume_rects[1].collidepoint(pos):
                manager.set_sfx_volume(max(0, min(1, manager.sfx_volume + step)))
            elif self.back_button_rect.collidepoint(pos):
                self.game.change_state(self.game.previous_state)

    def update(self):
        pass

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        title = self.title_font.render('Настройки', True, WHITE)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 85)))
        title = self.font.render('Язык', True, WHITE)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 160)))
        for language, rect in self.language_rects.items():
            pygame.draw.rect(surface, GRAY if get_language() == language else BLACK, rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)
            text = self.font.render('Русский' if language == 'ru' else 'English', True, WHITE)
            surface.blit(text, text.get_rect(center=rect.center))
        for name, value, rect in zip(('Музыка', 'Эффекты'), (self.game.music_manager.music_volume, self.game.music_manager.sfx_volume), self.volume_rects):
            pygame.draw.rect(surface, BLACK, rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)
            text = self.font.render(f'{tr(name)}: {round(value * 100)}%', True, WHITE)
            surface.blit(text, text.get_rect(center=rect.center))
        hint = self.small.render('ЛКМ — громче • ПКМ — тише', True, WHITE)
        surface.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 430)))
        for i, line in enumerate(('A / D — Движение', 'Shift — Бег', 'Пробел — Прыжок', 'ЛКМ — Атака 1/2/3', 'ПКМ — Защита')):
            image = self.small.render(line, True, WHITE)
            surface.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, 478 + i * 25)))
        pygame.draw.rect(surface, BLACK, self.back_button_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.back_button_rect, 2, border_radius=10)
        back = self.font.render('Назад', True, WHITE)
        surface.blit(back, back.get_rect(center=self.back_button_rect.center))
        if self.error:
            label(surface, self.small, self.error, (30, 690))


class InventoryPanel:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 17)
        self.panel_rect = pygame.Rect(36, 166, 654, 424)
        self.drag_from_index = None
        self.dragging_item = None
        self.hovered_item = self.hovered_rect = None
        self.icons = {}
        self.message = ''

    def icon(self, item_id):
        if item_id not in self.icons:
            self.icons[item_id] = pygame.transform.scale(load_image(ITEM_DATA[item_id]['icon']), (34, 34))
        return self.icons[item_id]

    def get_slot_rects(self):
        return [(i, pygame.Rect(58 + i % 8 * 68, 228 + i // 8 * 61, 58, 52))
                for i in range(self.game.player_inventory.max_slots)]

    def quick_rects(self):
        return [pygame.Rect(365 + i * 54, SCREEN_HEIGHT - 78, 48, 48) for i in range(10)]

    def handle_quickbar(self, event):
        if event.type == pygame.KEYDOWN and pygame.K_0 <= event.key <= pygame.K_9:
            self.use((event.key - pygame.K_1) % 10)
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
            pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            for i, rect in enumerate(self.quick_rects()):
                if rect.collidepoint(pos):
                    self.use(i)
                    return True
        return False

    def use(self, index):
        self.message = 'Предмет использован' if self.game.player_inventory.use_item(index) else 'Этот предмет сейчас не нужен или не используется'

    def handle_event(self, event):
        if self.handle_quickbar(event):
            return
        if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return
        pos = (event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
        index = next((i for i, rect in self.get_slot_rects() if rect.collidepoint(pos)), None)
        slots = self.game.player_inventory.slots
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3 and index is not None:
                self.use(index)
            elif event.button == 1 and index is not None and index < len(slots) and slots[index]:
                # Keep the source item intact while dragging, including during autosave.
                self.drag_from_index = index
        elif event.button == 1 and self.drag_from_index is not None:
            if index is not None:
                self.game.player_inventory.swap(self.drag_from_index, index)
            self.drag_from_index = None

    def draw_slot(self, surface, index, rect):
        pygame.draw.rect(surface, (32, 45, 62), rect, border_radius=7)
        pygame.draw.rect(surface, (87, 111, 137), rect, 1, border_radius=7)
        slots = self.game.player_inventory.slots
        if index < len(slots) and slots[index]:
            item_id, amount = slots[index]
            surface.blit(self.icon(item_id), self.icon(item_id).get_rect(center=rect.center))
            if amount > 1:
                label(surface, self.font, amount, (rect.right - 20, rect.bottom - 20))
            if item_id == self.game.player_inventory.equipped:
                pygame.draw.rect(surface, (222, 189, 113), rect, 2, border_radius=7)

    def draw_quickbar(self, surface):
        for i, rect in enumerate(self.quick_rects()):
            self.draw_slot(surface, i, rect)
            label(surface, self.font, (i + 1) % 10, (rect.x + 2, rect.y - 20), (185, 198, 211))

    def draw(self, surface):
        pygame.draw.rect(surface, (14, 23, 36), self.panel_rect, border_radius=13)
        pygame.draw.rect(surface, (129, 153, 170), self.panel_rect, 1, border_radius=13)
        label(surface, self.font, 'ПКМ — использовать / надеть • Esc — закрыть', (58, 185), (232, 206, 151))
        mouse = pygame.mouse.get_pos()
        mouse = mouse[0] / self.game.scale_x, mouse[1] / self.game.scale_y
        for index, rect in self.get_slot_rects():
            self.draw_slot(surface, index, rect)
            slots = self.game.player_inventory.slots
            if rect.collidepoint(mouse) and index < len(slots) and slots[index]:
                self.message = ITEM_DATA[slots[index][0]]['name']
        label(surface, self.font, self.message, (58, 552), (185, 204, 221))
