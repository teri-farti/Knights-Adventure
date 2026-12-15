"""Main-thread session synchronization, bounded to 20 snapshots per second."""
from localization import Font, t as tr, UserText, fit_image
import time
import pygame
from combat import attack_area
from item import Item
from campaign import Campaign
from enemy import Enemy, BossEnemy
from settings import FONT_PATH, SCREEN_HEIGHT
from settings import EFFECTS_ROCK_IMAGE, EFFECTS_ROCK_FRAMES
from effects import load_effect
from assets_cache import enemy_frames
from settings import MICKEYE_FRAMES, MAGICIAN_FRAMES, DAGOR_FRAMES, PLAYER_SIZE


def scene_name(game):
    state = game.current_state
    if state in (game.states['pause'], game.states['quest_log'], game.states['skill_tree']):
        state = game.previous_game_state
    return next((name for name, value in game.states.items() if value is state), 'playing')


def enemy_data(enemy, uid):
    return dict(id=uid, type=enemy.enemy_type, x=enemy.rect.x, y=enemy.rect.y,
                hp=float(enemy.current_health), max_hp=float(enemy.max_health),
                direction=enemy.facing_right, attacking=enemy.is_attacking,
                action=getattr(enemy, 'action', 'chase'), phase=getattr(enemy, 'phase', 1),
                windup=getattr(enemy, 'windup_timer', 0),
                projectiles=[dict(x=e.rect.x, y=e.rect.y, frame=int(e.frame_index))
                             for e in getattr(enemy, 'effects_group', [])
                             if e.__class__.__name__ == 'EnemyRockProjectile'])


def apply_enemy(enemy, data):
    enemy.rect.topleft = (data['x'], data['y'])
    enemy.current_health, enemy.max_health = data['hp'], data['max_hp']
    enemy.facing_right = data['direction']
    enemy.is_attacking = data['attacking']
    if isinstance(enemy, BossEnemy):
        enemy.dead = data['hp'] <= 0
        enemy.action = data['action']
        enemy.phase = data['phase']
        enemy.state = 'death' if enemy.dead else ('attack' if enemy.action == 'windup' else 'idle')
        enemy.animation_timer += .4
        enemy.animate(not enemy.dead)
    else:
        enemy.windup_timer = data.get('windup', 0)
        enemy.animate()
        enemy.effects_group.empty()
        frames = load_effect(EFFECTS_ROCK_IMAGE, EFFECTS_ROCK_FRAMES)
        for row in data.get('projectiles', []):
            effect = pygame.sprite.Sprite()
            effect.image = frames[min(row['frame'], len(frames) - 1)]
            effect.rect = effect.image.get_rect(topleft=(row['x'], row['y']))
            enemy.effects_group.add(effect)


def update_session(game, dt):
    client = game.client
    if not client or not client.connected:
        return
    game.network_timer += dt
    if game.network_timer < .05:
        return
    game.network_timer = 0
    scene = scene_name(game)
    p = game.player
    client.send_input(dict(x=p.rect.x, y=p.rect.y, hp=p.current_health,
                           dir=1 if p.facing_right else -1, state=p.current_animation,
                           attack=p.is_attacking, scene=scene, on_ground=p.on_ground))
    message = client.poll()
    if message:
        game.network_players = message['players']
        game.chat_messages = message.get('chat', [])
    if game.is_host:
        # Remote swings are resolved in the host simulation, never client HP reports.
        targets = list(game.enemies) if scene == 'playing' else []
        arena = game.states['enemy_castle']
        if scene == 'enemy_castle' and arena.boss:
            targets = [arena.boss]
        now = time.monotonic()
        cooldowns = getattr(game, '_remote_cooldowns', {})
        for pid, row in game.network_players.items():
            if pid == client.id or row['scene'] != scene or not row['attack'] or row['hp'] <= 0:
                continue
            if now < cooldowns.get(pid, 0):
                continue
            cooldowns[pid] = now + .45
            reach = 400 if row.get('class') in ('Dagor', 'Magician') else 100
            size = (112, 112) if row.get('class') == 'Magician' else PLAYER_SIZE
            hitbox = attack_area(pygame.Rect(row['x'], row['y'], *size), row['dir'] > 0, reach)
            for enemy in targets:
                if hitbox.colliderect(enemy.rect):
                    enemy.take_damage(20)
        game._remote_cooldowns = cooldowns
        coins = getattr(game, '_remote_coins', {})
        for pid, row in game.network_players.items():
            if pid == client.id or row['scene'] != 'playing' or row['hp'] <= 0:
                continue
            remote = pygame.Rect(row['x'], row['y'], p.rect.width, p.rect.height).inflate(80, 80)
            for item in game.items_on_ground.copy():
                if remote.colliderect(item.rect):
                    coins[pid] = coins.get(pid, 0) + 1
                    game.items_on_ground.remove(item)
        game._remote_coins = coins
        items = []
        for item in game.items_on_ground:
            if not hasattr(item, 'network_id'):
                game._next_item_id = getattr(game, '_next_item_id', 0) + 1
                item.network_id = str(game._next_item_id)
            items.append(dict(id=item.network_id, item_id=item.item_id, x=item.rect.x, y=item.rect.y))
        rows = []
        for enemy in game.enemies:
            if not hasattr(enemy, 'network_id'):
                game._next_enemy_id = getattr(game, '_next_enemy_id', 0) + 1
                enemy.network_id = str(game._next_enemy_id)
            rows.append(enemy_data(enemy, enemy.network_id))
        game.server.publish(dict(enemies=rows, campaign=game.campaign.to_dict(),
                                 scene=scene, width=game.world.width, boss=enemy_data(arena.boss, 'boss') if arena.boss else None,
                                 day=game.game_time.current_day,
                                 phase=game.game_time.day_phase, hours=game.game_time.current_time_of_day_hours,
                                 damage=getattr(game, '_remote_damage', {}), coins=coins, items=items))
    elif message and message.get('world'):
        world = message['world']
        if world.get('width', 250) != game.world.width:
            from world import World
            game.world = World(client.world_seed, width=world['width'])
            game.world.enemies = game.enemies
            game.world.items_on_ground = game.items_on_ground
            p.rect.midbottom = game.world.get_player_spawn_point()
            p.pos = pygame.Vector2(p.rect.topleft)
            game.world.ensure_chunks(p.rect.centerx)
        game.campaign = Campaign(world['campaign'])
        damage_total = world.get('damage', {}).get(client.id, 0)
        delta = damage_total - getattr(game, '_received_damage', 0)
        game._received_damage = damage_total
        if delta > 0:
            p.take_damage(delta)
        coin_total = world.get('coins', {}).get(client.id, 0)
        p.coins += max(0, coin_total - getattr(game, '_received_coins', 0))
        game._received_coins = coin_total
        game.game_time.current_day = world['day']
        game.game_time.day_phase = world['phase']
        game.game_time.current_time_of_day_hours = world.get('hours', 8)
        old = {getattr(e, 'network_id', None): e for e in game.enemies}
        game.enemies.empty()
        for row in world['enemies']:
            enemy = old.get(row['id'])
            if enemy is None:
                enemy = Enemy(row['x'], row['y'], row['type'])
                enemy.network_id = row['id']
            apply_enemy(enemy, row)
            game.enemies.add(enemy)
        if world['scene'] == 'enemy_castle' and scene in ('playing', 'castle') and p.current_health > 0 and game.campaign.stage < 6:
            if scene == 'playing':
                game.last_world_pos = p.rect.midbottom
            game.change_state(game.states['enemy_castle'])
            game.states['enemy_castle'].enter()
        arena = game.states['enemy_castle']
        if world['boss']:
            if arena.boss is None:
                arena.boss = BossEnemy(800, SCREEN_HEIGHT - 235)
            apply_enemy(arena.boss, world['boss'])
            arena.exit_open = arena.boss.dead
        old_items = {getattr(i, 'network_id', None): i for i in game.items_on_ground}
        game.items_on_ground.empty()
        for row in world.get('items', []):
            item = old_items.get(row['id'])
            if item is None:
                item = Item(row['x'], row['y'], row['item_id'])
                item.network_id = row['id']
            item.rect.topleft = row['x'], row['y']
            game.items_on_ground.add(item)
        if game.campaign.stage == 6 and scene != 'ending':
            game.change_state(game.states['ending'])


class RemoteTarget:
    def __init__(self, game, pid, row):
        self.game, self.pid = game, pid
        size = (112, 112) if row.get('class') == 'Magician' else PLAYER_SIZE
        self.rect = pygame.Rect(row['x'], row['y'], *size)
        self.on_ground = row.get('on_ground', True)
        self.is_hurt = False
        self.is_dead = row.get('hp', 0) <= 0

    def take_damage(self, damage):
        now = time.monotonic()
        times = getattr(self.game, '_remote_hurt_times', {})
        if now < times.get(self.pid, 0) or self.is_dead:
            return
        times[self.pid] = now + .5
        self.game._remote_hurt_times = times
        totals = getattr(self.game, '_remote_damage', {})
        totals[self.pid] = totals.get(self.pid, 0) + damage
        self.game._remote_damage = totals


def nearest_target(game, rect, scene):
    targets = [game.player]
    if game.is_host and game.client:
        targets += [RemoteTarget(game, pid, row) for pid, row in game.network_players.items()
                    if pid != game.client.id and row.get('scene') == scene and row.get('hp', 0) > 0]
    return min(targets, key=lambda p: abs(p.rect.centerx - rect.centerx))


def draw_players(game, surface, offset, scene):
    if not game.client:
        return
    font = getattr(game, '_network_font', None)
    if font is None:
        font = game._network_font = Font(FONT_PATH, 18)
    for pid, row in game.network_players.items():
        if pid == game.client.id or row.get('scene') != scene:
            continue
        position = (row['x'] + offset.x, row['y'] + offset.y)
        cls = row.get('class', 'Mickeye')
        frame_counts = {'Mickeye': MICKEYE_FRAMES, 'Magician': MAGICIAN_FRAMES, 'Dagor': DAGOR_FRAMES}
        if cls not in frame_counts:
            cls = 'Mickeye'
        animation = row.get('state', 'idle')
        if animation not in frame_counts[cls]:
            animation = 'idle'
        size = (112, 112) if cls == 'Magician' else PLAYER_SIZE
        frames = enemy_frames(f'assets/images/player/{cls}/{animation}.png', frame_counts[cls][animation], size)
        sprite = frames[int(time.monotonic() * 8) % len(frames)]
        if row.get('dir', 1) < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        surface.blit(sprite, position)
        label = font.render(UserText(row['name']), True, (110, 220, 255))
        surface.blit(label, (position[0], position[1] - 22))
