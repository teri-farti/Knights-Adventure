import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import ast
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame
import main
import localization as loc
from panels import SaveMenu
from UI import DialogUI, DialogChoiceUI, ShopUI
from quest import KillQuest, FetchQuest
from settings import BASIC_ITEMS, ITEM_DATA, WHITE
from enemy import BossEnemy


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.preference_patch = patch('localization.PREFERENCES_PATH', Path(self.directory.name) / 'preferences.json')
        self.preference_patch.start()
        self.save_patch = patch('game_data.SAVE_FILE_PATH', self.directory.name)
        self.save_patch.start()
        self.g = main.Game()
        self.g.start_new_game('Настройки', 42, 250, 1)

    def tearDown(self):
        loc.set_language('ru')
        self.g.close_network()
        self.preference_patch.stop()
        self.save_patch.stop()
        self.directory.cleanup()

    def test_language_selection_persists_and_preserves_the_active_game(self):
        p = self.g.player
        p.current_health = 73
        slots = list(self.g.player_inventory.slots)
        state = self.g.states['settings']
        self.g.change_state(state)
        state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=state.language_rects['en'].center))
        self.assertEqual('en', loc.get_language())
        self.assertEqual('World', self.g.states['new_game'].world_name_input)
        self.assertEqual('en', json.loads(loc.PREFERENCES_PATH.read_text())['language'])
        self.assertIs(p, self.g.player)
        self.assertEqual(73, p.current_health)
        self.assertEqual(slots, self.g.player_inventory.slots)
        loc.set_language('ru')
        loc.load_preferences()
        self.assertEqual('en', loc.get_language())
        loc.PREFERENCES_PATH.write_text('[]', encoding='utf-8')
        loc.load_preferences()
        self.assertEqual('ru', loc.get_language())

    def test_cached_titles_switch_in_both_directions_without_recreating_screens(self):
        state = self.g.states['join_server']
        center = state.title_rect.center
        for language, text in (('en', 'Join Server'), ('ru', 'Подключение')):
            self.g.set_language(language)
            expected = state.title_font.native.render(text, True, WHITE)
            self.assertEqual(pygame.image.tobytes(expected, 'RGBA'), pygame.image.tobytes(state.title_text, 'RGBA'))
            self.assertEqual(center, state.title_rect.center)
            self.assertEqual(state.title_text.get_size(), state.title_rect.size)

    def test_names_and_chat_are_not_translated(self):
        state = self.g.states['new_game']
        state.world_name_input = 'Мир'
        state._world_name_is_default = False
        self.g.set_language('en')
        self.assertEqual('Мир', state.world_name_input)
        self.assertEqual('Settings', loc.t('Настройки'))
        self.assertEqual('Настройки', loc.t(loc.UserText('Настройки')))
        self.g.save_current_game()
        self.assertIn('Настройки', SaveMenu(self.g).save_files)

    def test_typewriter_uses_translated_text_before_slicing_and_can_finish(self):
        loc.set_language('en')
        dialog = DialogUI(['Привет, путник.'])
        for _ in range(100):
            dialog.update(.04)
        self.assertEqual(len('Hello, traveler.'), dialog.char_index)
        dialog.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e), self.g)
        self.assertIsNone(self.g.ui.current_window)

    def test_dynamic_values_and_nested_item_names_translate(self):
        loc.set_language('en')
        self.assertEqual('Coins: 123', loc.t('Монеты: 123'))
        self.assertEqual('Level 2 • XP 18/100', loc.t('Уровень 2 • опыт 18/100'))
        self.assertEqual('Health Potion — 50 gold', loc.t('Зелье здоровья — 50 золота'))
        self.assertEqual('Bring 3x wood', loc.t('Принести 3x wood'))

    def test_all_english_screens_and_dialogs_render_without_russian_ui_text(self):
        self.g.set_language('en')
        self.g.save_current_game()
        self.g.states['load_game'].update()
        self.g.chat_messages = ['Назад']
        self.g.quest_manager.add(KillQuest('test', 'all', 3, {'coins': 10}))
        self.g.quest_manager.add(FetchQuest('test2', 'wood', 4, {'coins': 10}))
        self.g.states['enemy_castle'].boss = BossEnemy(800, 450)
        self.g.states['enemy_castle'].boss.action = 'windup'
        self.g.states['enemy_castle'].boss.attack_kind = 'wave'
        rendered, untranslated = [], []
        original = loc.Font.render
        def audit(font, text, *args, **kwargs):
            translated = loc.t(text)
            if not isinstance(text, loc.UserText) and re.search('[А-Яа-яЁё]', str(translated)):
                untranslated.append(text)
            rendered.append(str(translated))
            return original(font, text, *args, **kwargs)
        with patch.object(loc.Font, 'render', new=audit):
            for name, state in self.g.states.items():
                state.draw(self.g.display_surface)
            self.g.states['playing'].inventory_ui.message = ITEM_DATA['health_potion']['name']
            self.g.states['playing'].inventory_ui.draw(self.g.display_surface)
            dialog = DialogUI(self.g.campaign.talk_to_king())
            dialog.char_index = 20
            dialog.draw(self.g.display_surface)
            choices = DialogChoiceUI(['Привет, путник.'], [('Помочь', None), ('Отказаться', None)])
            choices.char_index = len(loc.t(choices.lines[0]))
            choices.draw(self.g.display_surface)
            ShopUI('Торговец', BASIC_ITEMS).draw(self.g.display_surface)
            for ending in ('destroy', 'guard'):
                self.g.campaign.stage = 6
                self.g.campaign.ending = ending
                self.g.states['ending'].draw(self.g.display_surface)
        self.assertEqual([], untranslated)
        self.assertIn('Single Player', rendered)
        self.assertIn('Health Potion', rendered)
        self.assertIn('JUMP!', rendered)
        self.assertNotIn('ЗОЛОТОЙ — ИЗУЧЕНО     БИРЮЗОВЫЙ — ДОСТУПНО     СЕРЫЙ — ЗАКРЫТО', rendered)

    def test_save_menu_reuses_main_menu_background_and_confirmed_deletion(self):
        self.g.save_current_game()
        menu = SaveMenu(self.g)
        main_menu = self.g.states['main_menu']
        self.assertEqual(pygame.image.tobytes(main_menu.background_image, 'RGB'), pygame.image.tobytes(menu.background_image, 'RGB'))
        _, _, rect = menu.rows()[0]
        self.g.set_language('en')
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)
        menu.handle_event(click)
        self.assertTrue(menu.save_files)
        menu.handle_event(click)
        self.assertFalse(menu.save_files)

    def test_catalog_covers_authored_russian_ui_and_story_strings(self):
        entries = loc.catalog()
        missing = []
        root = Path(__file__).resolve().parents[1]
        for path in root.glob('*.py'):
            if path.name == 'localization.py':
                continue
            tree = ast.parse(path.read_text(encoding='utf-8-sig'))
            parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
            for node in ast.walk(tree):
                parent = node
                diagnostic = False
                while parent in parents:
                    parent = parents[parent]
                    if isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name) and parent.func.id in ('print', 'ValueError', 'RuntimeError', 'FileNotFoundError'):
                        diagnostic = True
                if diagnostic:
                    continue
                text = None
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and not isinstance(parents.get(node), (ast.JoinedStr, ast.Expr)):
                    text = node.value
                elif isinstance(node, ast.JoinedStr):
                    chunks, index = [], 0
                    for part in node.values:
                        if isinstance(part, ast.Constant):
                            chunks.append(part.value)
                        else:
                            chunks.append('{' + str(index) + '}')
                            index += 1
                    text = ''.join(chunks)
                if text and re.search('[А-Яа-яЁё]', text) and text not in entries:
                    missing.append(f'{path.name}:{node.lineno}: {text}')
        self.assertEqual([], missing)
        self.assertTrue(all(not re.search('[А-Яа-яЁё]', english) for english in entries.values()))
        for source, english in entries.items():
            self.assertEqual(sorted(re.findall(r'\{\d+\}', source)), sorted(re.findall(r'\{\d+\}', english)))


if __name__ == '__main__':
    unittest.main()
