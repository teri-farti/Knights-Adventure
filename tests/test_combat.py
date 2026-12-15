import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from unittest.mock import patch
import pygame
import main
from combat import attack_area
from enemy import Enemy, BossEnemy
from network import update_session


class AttackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def setUp(self):
        self.g = self.game
        self.g.close_network()
        self.g.player_class = 'Mickeye'
        self.g.start_new_game('combat-test', 42, 250, 1)
        self.p = self.g.player
        self.p.is_attacking = True
        self.p.attack_hit = False
        self.p.current_attack_type = 1
        self.p.frame_index = 2

    def test_overlapping_enemy_is_hit_from_either_facing_once_per_swing(self):
        for facing in (False, True):
            for offset in (-30, 0, 30):
                with self.subTest(facing=facing, offset=offset):
                    enemy = Enemy(self.p.rect.x + offset, self.p.rect.y, 'goblin', 0)
                    self.p.facing_right = facing
                    self.p.attack_hit = False
                    hp = enemy.current_health
                    self.p.check_attack_hit([enemy], self.g)
                    self.assertLess(enemy.current_health, hp)
                    after = enemy.current_health
                    enemy.invincibility_timer = 0
                    self.p.check_attack_hit([enemy], self.g)
                    self.assertEqual(after, enemy.current_health)

    def test_boss_overlapping_player_receives_damage(self):
        boss = BossEnemy(self.p.rect.x - 40, self.p.rect.y - 20)
        hp = boss.current_health
        self.p.check_attack_hit([boss], self.g)
        self.assertLess(boss.current_health, hp)

    def test_forward_reach_is_kept_without_hitting_distant_or_rear_enemies(self):
        for facing in (False, True):
            area = attack_area(self.p.rect, facing)
            self.assertTrue(area.contains(self.p.rect))
            front = self.p.rect.move(self.p.rect.width * (1 if facing else -1), 0)
            self.assertTrue(area.contains(front))
            behind = self.p.rect.move(-self.p.rect.width if facing else self.p.rect.width, 0)
            self.assertFalse(area.colliderect(behind))
            far = self.p.rect.move(self.p.rect.width * (3 if facing else -3), 0)
            self.assertFalse(area.colliderect(far))

    def test_host_resolves_overlapping_remote_swing(self):
        from unittest.mock import Mock
        self.g.is_multiplayer = self.g.is_host = True
        self.g.client = Mock(connected=True, id='host')
        self.g.client.poll.return_value = None
        self.g.server = Mock()
        self.g.enemies.empty()
        enemy = Enemy(500, 300, 'goblin', 0)
        self.g.enemies.add(enemy)
        # The enemy is inside the rear half that the old remote hitbox skipped.
        enemy.rect = pygame.Rect(501, 305, 10, 20)
        self.g.network_players = {'guest': dict(x=500, y=300, hp=100, dir=1,
            state='attack1', scene='playing', attack=True, name='Guest', **{'class': 'Mickeye'})}
        hp = enemy.current_health
        update_session(self.g, .05)
        self.assertLess(enemy.current_health, hp)
        self.g.close_network()


if __name__ == '__main__':
    unittest.main()
