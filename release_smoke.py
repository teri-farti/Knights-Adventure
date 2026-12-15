"""Headless release verification, enabled only by the explicit --self-test flag."""
import json
import os
import sys
import tempfile
import traceback
from pathlib import Path


def run(game_factory, report_path=None):
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    import pygame
    import game_data
    import localization
    from enemy import Enemy, BossEnemy
    from runtime_paths import resource_directory
    result = {'status': 'failed', 'python': sys.version.split()[0], 'frozen': bool(getattr(sys, 'frozen', False))}
    old_saves, old_preferences = game_data.SAVE_FILE_PATH, localization.PREFERENCES_PATH
    game = None
    try:
        with tempfile.TemporaryDirectory(prefix='knights-adventure-check-') as directory:
            game_data.SAVE_FILE_PATH = str(Path(directory) / 'saves')
            localization.PREFERENCES_PATH = Path(directory) / 'preferences.json'
            game = game_factory()
            game.set_language('en')
            for player_class in ('Mickeye', 'Dagor', 'Magician'):
                game.player_class = player_class
                game.start_new_game('release-check', 12345, 250, 1)
                game.dt = 1 / 60
                for _ in range(10):
                    game.current_state.update()
                game.states['playing'].entering = False
                game.current_state.draw(game.display_surface)
            for state in game.states.values():
                state.draw(game.display_surface)
            game.states['playing'].inventory_ui.draw(game.display_surface)
            game.player_class = 'Mickeye'
            game.start_new_game('release-check', 42, 250, 1)
            player = game.player
            player.attack(1, game.camera.offset)
            player.frame_index = 2
            enemy = Enemy(player.rect.x, player.rect.y, 'goblin')
            boss = BossEnemy(player.rect.x - 20, player.rect.y - 20)
            hp, boss_hp = enemy.current_health, boss.current_health
            player.check_attack_hit([enemy, boss], game)
            assert enemy.current_health < hp and boss.current_health < boss_hp
            game.save_current_game()
            assert game.load_existing_game('release-check')
            assert localization.t('Загрузить игру') == 'Load Game'
            result.update(status='ok', version=(resource_directory() / 'VERSION').read_text().strip(),
                          checks=['all character classes', 'all screens', 'English UI', 'overlap damage', 'save/load'])
    except Exception:
        result['error'] = traceback.format_exc()
    finally:
        if game:
            game.close_network()
        pygame.quit()
        game_data.SAVE_FILE_PATH, localization.PREFERENCES_PATH = old_saves, old_preferences
        if report_path:
            Path(report_path).write_text(json.dumps(result, indent=2), encoding='utf-8')
        if sys.stdout is not None:
            print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'ok' else 1
