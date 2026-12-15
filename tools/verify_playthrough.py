"""Deterministic input bot: real movement, stamina, damage, AI and story gates.

Run from the repository root. Uses a temporary save directory, never user saves.
This verifies an automated route, not human playtesting or every possible seed.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import random
import argparse
import tempfile
from unittest.mock import patch
import pygame
import main
from objects import CastleEntrance, EnemyCastleEntrance


class SimulationClock:
    def get_time(self):
        return 17


class Keys:
    def __init__(self):
        self.pressed = set()

    def __getitem__(self, key):
        return key in self.pressed


def verify(seed=12345, max_frames=45000, ending='destroy'):
    random.seed(seed)
    game = main.Game()
    game.start_new_game('automated-playthrough', seed, 250, 1)
    game.player_inventory.use_item(0)
    game.clock = SimulationClock()
    game.dt = 1 / 60
    keys = Keys()
    minimum_hp = game.player.current_health
    milestones = []
    last_stage = -1
    last_x, stuck = game.player.rect.x, 0
    castle = next(o for o in game.world.objects if isinstance(o, CastleEntrance))
    enemy_castle = next(o for o in game.world.objects if isinstance(o, EnemyCastleEntrance))
    with tempfile.TemporaryDirectory() as saves, patch('game_data.SAVE_FILE_PATH', saves), \
            patch('pygame.key.get_pressed', return_value=keys):
        for frame in range(max_frames):
            p, c = game.player, game.campaign
            keys.pressed.clear()
            if c.stage != last_stage:
                milestones.append({'stage': c.stage, 'frame': frame, 'hp': round(p.current_health, 1)})
                last_stage = c.stage
            minimum_hp = min(minimum_hp, p.current_health)
            if p.current_health <= 0 or game.current_state is game.states['game_over']:
                raise AssertionError(f'Bot died: frame={frame}, stage={c.stage}, pos={p.rect.topleft}')
            if p.current_health < p.max_health * .55:
                index = next((i for i, s in enumerate(game.player_inventory.slots) if s and s[0] == 'health_potion'), None)
                if index is not None:
                    game.player_inventory.use_item(index)
            state = game.current_state
            target_x = p.rect.centerx
            aim = p.rect.center
            if state is game.states['playing']:
                if c.stage in (0, 3):
                    destination = castle
                elif c.stage >= 4:
                    destination = enemy_castle
                else:
                    enemies = [e for e in game.enemies if e.current_health > 0 and (c.stage != 2 or e.enemy_type == 'vedm')]
                    destination = min(enemies, key=lambda e: abs(e.rect.centerx - p.rect.centerx)) if enemies else castle
                target_x = destination.rect.centerx
                nearby = [e for e in game.enemies if e.current_health > 0 and abs(e.rect.centerx - p.rect.centerx) < 150]
                if nearby:
                    foe = min(nearby, key=lambda e: abs(e.rect.centerx - p.rect.centerx))
                    aim = foe.rect.center
                    target_x = foe.rect.centerx
                    if foe.rect.centery < p.rect.centery - 40 and p.on_ground:
                        p.jump()
                    if abs(target_x - p.rect.centerx) < 95 and abs(foe.rect.centery - p.rect.centery) < 50:
                        p.facing_right = target_x >= p.rect.centerx
                        p.attack(3, game.camera.offset)
                        target_x = p.rect.centerx
                if isinstance(destination, (CastleEntrance, EnemyCastleEntrance)) and destination.can_interact(p) and not state.exiting:
                    destination.interact(game)
            elif state is game.states['castle']:
                if c.stage in (0, 3):
                    king = state.king
                    target_x = king.rect.centerx
                    if king.can_interact(p):
                        king.interact(game)
                        game.ui.close()
                else:
                    target_x = 15
            elif state is game.states['enemy_castle']:
                boss = state.boss
                if boss and not boss.dead:
                    aim = boss.rect.center
                    dx = boss.rect.centerx - p.rect.centerx
                    if boss.action == 'windup':
                        if boss.attack_kind == 'wave':
                            p.jump()
                        target_x = p.rect.centerx - (160 if dx > 0 else -160)
                        if p.rect.left < 45 or p.rect.right > 1220:
                            p.jump()
                            target_x = boss.rect.centerx + (180 if dx > 0 else -180)
                    else:
                        target_x = boss.rect.centerx - (110 if dx > 0 else -110)
                        if abs(dx) < 150:
                            p.facing_right = dx > 0
                            p.attack(3, pygame.Vector2())
                else:
                    target_x = 15
            elif state is game.states['ending']:
                state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1 if ending == 'destroy' else pygame.K_2))
                assert c.stage == 6 and c.ending == ending
                return {'seed': seed, 'class': 'Mickeye', 'difficulty': 'Easy',
                        'frames': frame, 'minimum_hp': round(minimum_hp, 1),
                        'remaining_hp': round(p.current_health, 1), 'milestones': milestones,
                        'ending': c.ending}
            if abs(target_x - p.rect.centerx) > 8:
                keys.pressed.add(pygame.K_d if target_x > p.rect.centerx else pygame.K_a)
            stuck = stuck + 1 if abs(p.rect.x - last_x) < 2 and keys.pressed else 0
            if stuck > 8 and p.on_ground:
                p.jump()
            last_x = p.rect.x
            with patch('pygame.mouse.get_pos', return_value=(aim[0] + (game.camera.offset.x if state is game.states['playing'] else 0), aim[1] + (game.camera.offset.y if state is game.states['playing'] else 0))):
                state.update()
        near = [(e.enemy_type, e.rect.topleft, e.current_health) for e in game.enemies if abs(e.rect.x - game.player.rect.x) < 400]
        raise AssertionError(f'Bot stalled: stage={game.campaign.stage}, pos={game.player.rect.topleft}, kills={game.campaign.kills}, stamina={p.current_stamina}, attack={p.is_attacking}/{p.frame_index}/{p.attack_hit}, near={near}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=12345)
    parser.add_argument('--ending', choices=('destroy', 'guard'), default='destroy')
    args = parser.parse_args()
    print(json.dumps(verify(seed=args.seed, ending=args.ending), indent=2))
