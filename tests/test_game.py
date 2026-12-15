import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import random
import threading
import time
import tempfile
import unittest
from unittest.mock import patch
import pygame
import main
from campaign import Campaign
from client import GameClient
from server import GameServer
from effects import EnemyRockProjectile
from enemy import BossEnemy, Enemy
from world import World
from settings import TILE_SIZE, WORLD_WIDTH, SCREEN_HEIGHT
from protocol import pack, unpack
from network import update_session


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def setUp(self):
        self.g = self.game
        self.g.close_network()
        self.g.player_class = 'Mickeye'
        self.g.start_new_game('regression', 12345, 40, 1)
        self.g.dt = 1 / 60
        self.g.clock.tick(60)

    def test_seed_does_not_change_global_random(self):
        before = random.getstate()
        other = World(12345)
        self.assertEqual(before, random.getstate())
        self.assertEqual(self.g.world.surface_height, other.surface_height)
        self.assertEqual(self.g.world.biome_map, other.biome_map)

    def test_chunk_eviction_regeneration_and_seams(self):
        w = self.g.world
        snapshot = lambda tiles: [(t.rect.topleft, t.tile_type) for t in tiles]
        first = snapshot(w.generate_chunk(0))
        w.ensure_chunks(WORLD_WIDTH * TILE_SIZE - 1)
        self.assertNotIn(0, w.chunks)
        w.ensure_chunks(0)
        self.assertEqual(first, snapshot(w.chunks[0]))
        for x in range(0, WORLD_WIDTH * TILE_SIZE, TILE_SIZE * 9):
            w.ensure_chunks(x)
            self.assertLessEqual(len(w.chunks), 5)
        heights = list(w.surface_height.values())
        self.assertTrue(all(y % TILE_SIZE == 0 for y in heights))

    def test_collision_query_matches_full_active_tiles(self):
        w = self.g.world
        r = self.g.player.rect
        selected = w.collision_tiles(r)
        expected = [t for t in w.tiles if t.rect.colliderect(r.inflate(TILE_SIZE * 2, TILE_SIZE * 2))]
        self.assertEqual(set(selected), set(expected))
        self.assertLess(len(selected), 30)

    def test_large_world_seed_string_and_bounded_chunks(self):
        w = World('winter-road', width=1000)
        self.assertEqual(1000, len(w.surface_height))
        self.assertLessEqual(len(w.chunks), 5)
        self.assertLess(len(w.tiles), 16 * 5 * 40)
        self.assertEqual(w.world_seed, World('winter-road', width=1000).world_seed)
        w.ensure_chunks(0, [999 * TILE_SIZE])
        self.assertIn(0, w.chunks)
        self.assertIn(999 // 16, w.chunks)

    def test_witch_projectile_is_horizontal_and_expires(self):
        for direction in (-1, 1):
            projectile = EnemyRockProjectile((0, -10000), direction, 8, 'enemy')
            group = pygame.sprite.Group(projectile)
            self.assertEqual(projectile.velocity.x, direction * 7)
            self.assertLess(projectile.velocity.y, 0)
            for _ in range(241):
                group.update([], self.g.player, [])
            self.assertEqual(len(group), 0)

    def test_castle_round_trip_restores_rect_position_velocity_camera(self):
        for name in ('castle', 'enemy_castle'):
            self.g.last_world_pos = self.g.player.rect.midbottom
            expected = self.g.last_world_pos
            self.g.player.rect.midbottom = (300, SCREEN_HEIGHT - 75)
            self.g.player.pos.update(self.g.player.rect.topleft)
            self.g.player.vel_y = 10
            self.g.states[name].finish_exit()
            self.assertEqual(expected, self.g.player.rect.midbottom)
            self.assertEqual(tuple(self.g.player.pos), tuple(self.g.player.rect.topleft))
            self.assertEqual(0, self.g.player.vel_y)

    def test_damage_is_applied_once_and_invulnerability_works(self):
        p = self.g.player
        p.armor = 0
        p.current_health = 100
        p.is_hurt = False
        p.take_damage(10)
        self.assertEqual(90, p.current_health)
        p.take_damage(10)
        self.assertEqual(90, p.current_health)

    def test_complete_story_with_early_witch_kill_and_save_reload(self):
        c = self.g.campaign
        c.enemy_killed('vedm')
        c.talk_to_king()
        for _ in range(3):
            c.enemy_killed('goblin')
        self.assertEqual(3, c.stage)
        c.talk_to_king()
        self.assertEqual(4, c.stage)
        arena = self.g.states['enemy_castle']
        self.g.last_world_pos = self.g.player.rect.midbottom
        arena.enter()
        self.g.change_state(arena)
        arena.boss.take_damage(arena.boss.max_health)
        arena.update()
        self.assertTrue(arena.exit_open)
        self.assertEqual(5, c.stage)
        arena.finish_exit()
        self.assertIs(self.g.current_state, self.g.states['ending'])
        with patch('main.save_game') as save:
            self.g.current_state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
        saved = save.call_args.args[0]
        self.assertEqual('destroy', saved.campaign['ending'])
        with patch('main.load_game', return_value=saved):
            self.g.load_existing_game('regression')
        self.assertEqual(6, self.g.campaign.stage)
        self.assertIs(self.g.current_state, self.g.states['ending'])

    def test_boss_windup_single_hit_recovery_phases(self):
        boss = BossEnemy(500, 300)
        target = self.g.player
        target.rect.topleft = (550, 300)
        boss.timer = 0
        with patch.object(target, 'take_damage') as hurt:
            boss.update(target.rect, [], .016, True, target, [])
            self.assertEqual('windup', boss.action)
            self.assertEqual(0, hurt.call_count)
            for _ in range(25):
                boss.update(target.rect, [], .05, True, target, [])
                target.rect.center = boss.rect.center
            self.assertLessEqual(hurt.call_count, 1)
        boss.current_health = boss.max_health * .2
        boss.update(target.rect, [], .016, True, target, [])
        self.assertEqual(3, boss.phase)

    def test_arena_has_attack_events_pause_and_no_respawn(self):
        arena = self.g.states['enemy_castle']
        arena.enter()
        self.g.change_state(arena)
        arena.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertIs(arena, self.g.previous_game_state)
        self.g.campaign.stage = 5
        arena.boss = None
        arena.spawn_boss()
        self.assertIsNone(arena.boss)
        self.assertTrue(arena.exit_open)

    def test_playing_update_draw_and_all_classes(self):
        for cls in ('Mickeye', 'Dagor', 'Magician'):
            self.g.player_class = cls
            self.g.start_new_game('regression', 5, 40, 1)
            for _ in range(5):
                self.g.current_state.update()
            self.g.current_state.draw(self.g.display_surface)

    def test_items_survive_below_screen_and_land_on_terrain(self):
        from item import Item
        item = Item(self.g.player.rect.centerx, self.g.player.rect.bottom - 40, 'gold_coin')
        group = pygame.sprite.Group(item)
        for _ in range(120):
            item.update(self.g.world.collision_tiles(item.rect))
        self.assertIn(item, group)
        self.assertEqual(self.g.world.get_surface_y(item.rect.centerx // TILE_SIZE), item.rect.bottom)

    def test_character_enter_matches_button_and_dialog(self):
        from game_states import CharacterCreationState
        state = CharacterCreationState(self.g)
        state.active_input_field = None
        state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertIs(self.g.current_state, self.g.states['new_game'])

    def test_actual_death_awards_story_once(self):
        self.g.campaign.talk_to_king()
        enemy = Enemy(self.g.player.rect.x - 50, self.g.player.rect.y, 'goblin')
        self.g.enemies.empty()
        self.g.enemies.add(enemy)
        enemy.take_damage(enemy.max_health + 100)
        self.g.current_state.update()
        self.assertEqual(1, self.g.campaign.kills)
        self.g.current_state.update()
        self.assertEqual(1, self.g.campaign.kills)

    def test_two_game_sessions_sync_enemy_attack_arena_and_ending(self):
        server = GameServer(port=0, world_seed=12345)
        thread = threading.Thread(target=server.start, daemon=True)
        thread.start()
        guest = None
        try:
            host = self.g
            host.is_multiplayer = host.is_host = True
            host.server = server
            host.client = GameClient('127.0.0.1', server.port)
            host.start_new_game('host', 0, 500, 1)
            guest = main.Game()
            guest.is_multiplayer = True
            guest.client = GameClient('127.0.0.1', server.port)
            guest.start_new_game('guest', 0, 250, 1)

            def pump(count=12):
                for _ in range(count):
                    update_session(host, .05)
                    update_session(guest, .05)
                    time.sleep(.015)

            pump()
            self.assertEqual(500, guest.world.width)
            self.assertEqual(host.world.surface_height, guest.world.surface_height)
            self.assertEqual(2, len(guest.network_players))
            host.enemies.empty()
            enemy = Enemy(guest.player.rect.right + 4, guest.player.rect.y, 'goblin')
            host.enemies.add(enemy)
            guest.player.is_attacking = True
            guest.player.facing_right = True
            pump()
            self.assertLess(enemy.current_health, enemy.max_health)
            self.assertEqual(1, len(guest.enemies))
            guest.states['playing'].draw(guest.display_surface)
            host.campaign.stage = 4
            host.last_world_pos = host.player.rect.midbottom
            host.change_state(host.states['enemy_castle'])
            host.states['enemy_castle'].enter()
            pump()
            self.assertIs(guest.current_state, guest.states['enemy_castle'])
            self.assertIsNotNone(guest.states['enemy_castle'].boss)
            host.campaign.stage = 6
            host.campaign.ending = 'guard'
            pump()
            self.assertEqual('guard', guest.campaign.ending)
            self.assertIs(guest.current_state, guest.states['ending'])
        finally:
            if guest:
                guest.close_network()
            self.g.close_network()
            server.close()
            thread.join(2)


class TransportTests(unittest.TestCase):
    def test_save_round_trip_with_unicode_name_and_ending(self):
        import game_data
        data = game_data.GameData()
        data.campaign = {'stage': 6, 'ending': 'destroy'}
        with tempfile.TemporaryDirectory() as directory:
            with patch('game_data.SAVE_FILE_PATH', directory):
                game_data.save_game(data, 'Рассвет: север/замок')
                loaded = game_data.load_game('Рассвет: север/замок')
                self.assertEqual(data.campaign, loaded.campaign)
                self.assertTrue(game_data.has_save_file())
                self.assertEqual(1, len(os.listdir(directory)))

    def test_two_clients_shared_seed_positions_chat_disconnect(self):
        server = GameServer(port=0, world_seed=917)
        thread = threading.Thread(target=server.start, daemon=True)
        thread.start()
        clients = []
        try:
            clients = [GameClient('127.0.0.1', server.port) for _ in range(2)]
            for index, client in enumerate(clients):
                self.assertEqual(917, client.world_seed)
                client.send_join(f'Игрок {index}', 'Mickeye')
                client.send_input(dict(x=index * 100, y=50, attack=False))
            clients[1].send_chat('Привет')
            deadline = time.monotonic() + 2
            message = None
            while time.monotonic() < deadline:
                data = clients[0].poll()
                if data and len(data['players']) == 2 and data['chat']:
                    message = data
                    break
                time.sleep(.02)
            self.assertIsNotNone(message)
            self.assertEqual(100, message['players'][clients[1].id]['x'])
            self.assertIn('Привет', message['chat'][0])
            clients[1].close()
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline and clients[1].id in server.players:
                time.sleep(.02)
            self.assertNotIn(clients[1].id, server.players)
        finally:
            for client in clients:
                client.close()
            server.close()
            thread.join(2)

    def test_protocol_rejects_invalid_shapes_and_nonfinite_values(self):
        self.assertEqual({'text': 'Привет'}, unpack(pack({'text': 'Привет'})))
        with self.assertRaises(ValueError):
            unpack(b'[]')
        with self.assertRaises(ValueError):
            pack({'x': float('nan')})


if __name__ == '__main__':
    unittest.main()
