"""Run from the repository root: python tools/benchmark_world.py [--baseline HEAD]."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
import main  # Initialize the project's existing circular import graph.
from world import World


def measure(factory, streamed):
    from assets_cache import load_image, enemy_frames
    load_image.cache_clear()
    enemy_frames.cache_clear()
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        world = factory(world_seed=12345)
    startup_ms = (time.perf_counter() - start) * 1000
    x, y = world.get_player_spawn_point()
    rect = pygame.Rect(x, y, 48, 64)
    start = time.perf_counter()
    for _ in range(1000):
        if streamed:
            world.collision_tiles(rect)
        else:
            [tile for tile in world.tiles if tile.rect.colliderect(rect.inflate(128, 128))]
    collision_us = (time.perf_counter() - start) * 1000
    screen = pygame.Surface((1280, 720))
    offset = pygame.Vector2(640 - x, 360 - y)
    start = time.perf_counter()
    for _ in range(100):
        world.draw(screen, offset)
    draw_ms = (time.perf_counter() - start) * 10
    return dict(startup_ms=round(startup_ms, 2), active_tiles=len(world.tiles),
                collision_query_us=round(collision_us, 2), draw_ms=round(draw_ms, 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline', help='Local Git revision containing the previous world.py')
    args = parser.parse_args()
    pygame.init()
    pygame.display.set_mode((1280, 720))
    results = {}
    if args.baseline:
        source = subprocess.check_output(['git', 'show', args.baseline + ':world.py']).decode('utf-8-sig')
        source = source.replace('from asyncio.windows_events import NULL', '')
        namespace = {'__name__': 'baseline_world'}
        exec(compile(source, '<baseline world.py>', 'exec'), namespace)
        results['baseline'] = measure(namespace['World'], False)
    results['chunked'] = measure(World, True)
    print(json.dumps(results, indent=2))
    pygame.quit()
