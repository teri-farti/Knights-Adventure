import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import io
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame
import main
import game_data
from enemy import Enemy
from inventory import Inventory
from panels import InventoryPanel, SaveMenu
from objects import House
from world import World, Decor
from settings import GOBLIN_HEALTH, GOBLIN_DAMAGE, BASIC_ITEMS
from UI import ShopUI


class ProgressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def setUp(self):
        self.g = self.game
        self.g.close_network()
        self.g.player_class = 'Mickeye'
        self.g.start_new_game('chapter.1', 42, 250, 1)
        self.g.dt = 1 / 60
        self.g.scale_x = self.g.scale_y = 1

    def test_consumables_work_on_use_not_on_pickup(self):
        p = self.g.player
        p.current_health = 20
        inv = Inventory(p)
        self.assertTrue(inv.add_item('health_potion', 2))
        self.assertEqual(20, p.current_health)
        self.assertTrue(inv.use_item(0))
        self.assertEqual(70, p.current_health)
        self.assertEqual(1, inv.get_item_count('health_potion'))
        p.current_health = p.max_health
        self.assertFalse(inv.use_item(0))
        self.assertEqual(1, inv.get_item_count('health_potion'))

    def test_weapon_equips_once_without_being_consumed(self):
        p, inv = self.g.player, self.g.player_inventory
        damage = p.get_attack_damage(3)
        self.assertTrue(inv.use_item(0))
        self.assertGreater(p.get_attack_damage(3), damage)
        damage = p.get_attack_damage(3)
        self.assertFalse(inv.use_item(0))
        self.assertEqual(damage, p.get_attack_damage(3))
        self.assertEqual(1, inv.get_item_count('wooden_sword'))

    def test_drag_swaps_items_and_empty_slots_are_safe(self):
        inv = self.g.player_inventory
        original = list(inv.slots)
        inv.swap(0, 1)
        self.assertEqual(original, [inv.slots[1], inv.slots[0]])
        inv.swap(1, 25)
        self.assertIsNone(inv.slots[1])
        self.assertFalse(inv.use_item(1))
        self.assertTrue(inv.add_item('mana_potion'))
        self.assertEqual(1, inv.get_item_count('wooden_sword'))

    def test_full_inventory_does_not_partially_take_a_pickup(self):
        inv = Inventory(self.g.player)
        inv.max_slots = 1
        inv.add_item('health_potion', 4)
        self.assertFalse(inv.add_item('health_potion', 2))
        self.assertEqual(4, inv.get_item_count('health_potion'))

    def test_inventory_click_and_quickbar_keys_use_items(self):
        p = self.g.player
        p.current_health = 20
        state = self.g.states['playing']
        state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=state.inventory_button_rect.center))
        self.assertTrue(state.inventory_open)
        self.assertEqual(0, p.click_count)
        panel = InventoryPanel(self.g)
        rect = panel.get_slot_rects()[1][1]
        panel.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=rect.center))
        self.assertEqual(70, p.current_health)
        self.g.states['playing'].handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2, unicode='2'))
        self.assertEqual(120, p.current_health)

    def test_shop_potion_enters_inventory_before_it_can_be_used(self):
        p = self.g.player
        p.current_health = 20
        p.coins = 100
        shop = ShopUI('shop', BASIC_ITEMS)
        shop.selected = next(i for i, item in enumerate(shop.items) if item['id'] == 'health_potion')
        count = self.g.player_inventory.get_item_count('health_potion')
        self.assertTrue(shop.buy(p))
        self.assertEqual(count + 1, self.g.player_inventory.get_item_count('health_potion'))
        self.assertEqual(20, p.current_health)
        self.assertEqual(50, p.coins)

    def test_legacy_numpy_integer_and_float_decode_without_numpy(self):
        for code, raw, expected in (('i4', struct.pack('<i', 42), 42), ('f8', struct.pack('<d', 2.5), 2.5)):
            data = (b'\x80\x04cnumpy._core.multiarray\nscalar\ncnumpy\ndtype\n\x8c\x02' + code.encode()
                    + b'\x85RC' + bytes([len(raw)]) + raw + b'\x86R.')
            self.assertEqual(expected, game_data._SaveUnpickler(io.BytesIO(data)).load())

    def test_load_and_autosave_keep_manual_slot_and_progress(self):
        with tempfile.TemporaryDirectory() as directory, patch('game_data.SAVE_FILE_PATH', directory):
            p = self.g.player
            self.g.player_inventory.use_item(0)
            tree = self.g.states['skill_tree']
            p.skill_points = 2
            tree.selected = 'core_1'
            self.assertTrue(tree.upgrade())
            saved_speed = p.speed
            p.current_health = 100
            self.g.save_current_game()
            p.current_health = 90
            self.g.update_autosave(59)
            self.assertNotIn('chapter.1_autosave', game_data.list_save_files())
            self.g.update_autosave(1)
            self.assertEqual({'chapter.1', 'chapter.1_autosave'}, set(game_data.list_save_files()))
            self.assertEqual(100, game_data.load_game('chapter.1').player_health)
            self.g.campaign.talk_to_king()
            self.g.update_autosave(.01)
            self.assertEqual(1, game_data.load_game('chapter.1_autosave').campaign['stage'])
            self.assertTrue(self.g.load_existing_game('chapter.1_autosave'))
            self.assertEqual(90, self.g.player.current_health)
            self.assertAlmostEqual(saved_speed, self.g.player.speed)
            self.assertTrue(self.g.states['skill_tree'].skills['core_1'].unlocked())
            self.assertFalse(self.g.states['skill_tree'].upgrade())
            self.assertEqual('wooden_sword', self.g.player_inventory.equipped)

    def test_corrupt_save_does_not_destroy_the_running_game(self):
        p = self.g.player
        with tempfile.TemporaryDirectory() as directory, patch('game_data.SAVE_FILE_PATH', directory):
            Path(directory, 'broken.sav').write_bytes(b'invalid pickle')
            self.assertFalse(self.g.load_existing_game('broken'))
            self.assertIs(p, self.g.player)

    def test_legacy_positions_are_migrated_to_the_new_terrain(self):
        with patch('main.save_game') as save:
            self.g.save_current_game()
        data = save.call_args.args[0]
        data.generation_version = 0
        data.player_y = 0
        data.enemies_data = []
        for obj in data.objects_data:
            obj['y'] = 0
        with patch('main.load_game', return_value=data):
            self.assertTrue(self.g.load_existing_game('legacy'))
        self.assertEqual(self.g.world.get_top_solid_tile_pos(self.g.player.rect.centerx)[1], self.g.player.rect.bottom)
        self.assertTrue(any(e.enemy_type == 'vedm' for e in self.g.enemies))
        for obj in self.g.world.objects:
            if isinstance(obj, House):
                self.assertEqual(self.g.world.get_surface_y(obj.rect.centerx // 64), obj.rect.bottom)

    def test_delete_button_requires_second_click_and_removes_only_selected_file(self):
        with tempfile.TemporaryDirectory() as directory, patch('game_data.SAVE_FILE_PATH', directory):
            self.g.save_current_game()
            self.g.save_current_game(autosave=True)
            menu = SaveMenu(self.g)
            name, _, rect = menu.rows()[0]
            click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)
            menu.handle_event(click)
            self.assertEqual(2, len(game_data.list_save_files()))
            menu.handle_event(click)
            self.assertEqual(1, len(game_data.list_save_files()))
            self.assertNotIn(name, game_data.list_save_files())

    def test_enemy_updates_with_tile_lists_and_warns_before_attacking(self):
        p = self.g.player
        enemy = Enemy(p.rect.x - 100, p.rect.y, 'goblin', 0)
        self.assertLess(enemy.max_health, GOBLIN_HEALTH)
        self.assertLess(enemy.damage, GOBLIN_DAMAGE)
        enemy.attack()
        self.assertGreater(enemy.windup_timer, 0)
        self.assertFalse(enemy.is_attacking)
        for _ in range(22):
            enemy.update_timers()
        self.assertTrue(enemy.is_attacking)
        for _ in range(40):
            enemy.update(p.rect, self.g.world.collision_tiles(enemy.rect), 'day', p.on_ground, p, self.g.enemies)

    def test_terrain_remains_jumpable_and_buildings_stay_grounded(self):
        for seed in (7, 42, 12345):
            w = World(seed)
            self.assertTrue(all(abs(w.surface_height[x] - w.surface_height[x - 1]) <= 64 for x in range(1, w.width)))
            for obj in w.objects:
                if isinstance(obj, House):
                    self.assertEqual(w.get_surface_y(obj.rect.centerx // 64), obj.rect.bottom)

    def test_decor_does_not_draw_outside_surface_tile(self):
        image = pygame.Surface((140, 180), pygame.SRCALPHA)
        image.fill((255, 255, 255))
        decor = Decor(100, 150, image, fif=False)
        decor.surface_bounds = pygame.Rect(64, 86, 64, 64)
        screen = pygame.Surface((200, 200), pygame.SRCALPHA)
        decor.draw(screen, pygame.Vector2())
        bounds = screen.get_bounding_rect()
        self.assertTrue(decor.surface_bounds.contains(bounds))
        self.assertEqual(screen.get_rect(), screen.get_clip())

    def test_skill_tree_return_and_disabled_form_are_consistent(self):
        tree = self.g.states['skill_tree']
        self.g.change_state(tree)
        tree.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertIs(self.g.current_state, self.g.states['playing'])
        tree.load_tree_state({'unlocked_skills': ['form_shadow']})
        self.assertTrue(tree.skills['form_shadow'].unlocked())
        self.assertTrue(tree.skills['form_assassin'].disabled)
        tree.draw(self.g.display_surface)


if __name__ == '__main__':
    unittest.main()
