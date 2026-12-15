
import pygame
from assets_cache import load_image
from perlin_noise import PerlinNoise
import random
import hashlib
from settings import *
from objects import *


class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, image, tile_type):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.tile_type = tile_type


class World:
    def __init__(self, world_seed=None, width=WORLD_WIDTH):
        self.width = max(250, min(2000, int(width)))

        self.city_progress = {}
        self.village_progress = {}
        self.settlements = []
        self.surface_height = {}

        if world_seed is None or world_seed == '':
            world_seed = random.randrange(10**13)
        try:
            self.world_seed = int(world_seed)
        except (ValueError, TypeError):
            self.world_seed = int.from_bytes(hashlib.sha256(str(world_seed).encode('utf-8')).digest()[:8], 'big')
        rng_state = random.getstate()
        random.seed(self.world_seed)

        self.elevation_noise_generator = PerlinNoise(octaves=4, seed=random.randint(0, 10000000000000))
        self.biome_noise_generator = PerlinNoise(octaves=2, seed=random.randint(0, 10000000000000))
        self.cave_noise = PerlinNoise(octaves=3, seed=random.randint(0, 10000000000000))
        self.mountain_noise = PerlinNoise(octaves=3, seed=random.randint(0, 10000000000000))
        self.quarry_noise = PerlinNoise(octaves=2, seed=random.randint(0, 10000000000000))
        self.decor_spawner = DecorSpawner(self)
        self.player_spawn_city = None
        self.biome_map = {}
        self.tiles = pygame.sprite.Group()
        self.objects = pygame.sprite.Group()
        self.caves = set()
        self.lakes = set()
        try:
            self.generate_world()
        finally:
            random.setstate(rng_state)



        self.enemies = pygame.sprite.Group()
        self.items_on_ground = pygame.sprite.Group()

    def get_player_spawn_point(self):

        if self.player_spawn_city:
            x = self.player_spawn_city["x"]
            y = self.get_surface_y(x)
            if y:
                return (
                    x * TILE_SIZE + TILE_SIZE // 2,
                    y - TILE_SIZE
                )

        return SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

    CHUNK_SIZE = 16
    ACTIVE_RADIUS = 2

    def generate_world(self):
        """Prepare column metadata; materialize only nearby terrain chunks."""
        self.chunks = {}
        self.tile_images = {}
        paths = {GROUND_TILE_IMAGE, GRASS_TILE_IMAGE, WATER_GRASS_IMAGE,
                 WATER_GROUND_IMAGE, SAND_GRASS_IMAGE, SAND_GROUND_IMAGE,
                 SNOW_GRASS_IMAGE, SNOW_GROUND_IMAGE, MOUNTAIN_GROUND_IMAGE,
                 MOUNTAIN_GRASS_IMAGE, CAVE_TILE_IMAGE, SNOW_CAVE_IMAGE, SAND_CAVE_IMAGE}
        for path in paths:
            try:
                image = pygame.image.load(path).convert_alpha()
                self.tile_images[path] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
            except (pygame.error, FileNotFoundError):
                image = pygame.Surface((TILE_SIZE, TILE_SIZE))
                image.fill(BROWN)
                self.tile_images[path] = image
        self.column_biomes = {}
        self.water_columns = set()
        self.zones = {}
        self.settlements = [
            {"x": int(self.width * .15), "faction": "monster", "type": "city"},
            {"x": int(self.width * .85), "faction": "human", "type": "city"},
        ]
        self.player_spawn_city = self.settlements[1]
        if self.width >= 500:
            self.settlements.append({'x': int(self.width * .55), 'faction': 'human', 'type': 'village'})
        for x in range(self.width):
            elevation = self.elevation_noise_generator([x * PERLIN_SCALE])
            height = WORLD_HEIGHT - GROUND_LEVEL_OFFSET - round((elevation + 1) * WORLD_HEIGHT / 4)
            mountain = self.mountain_noise([x * .01])
            if mountain > .4:
                height -= int(mountain * 12)
            self.surface_height[x] = max(6, min(WORLD_HEIGHT - 3, height)) * TILE_SIZE
            value = (self.biome_noise_generator([x * BIOME_SCALE, 0]) + 1) / 2
            self.column_biomes[x] = value
            self.biome_map[x] = self.get_biome_settings(value)['type']
        self.spawn_all_settlements(self.tile_images, 0.5, 0.3)
        # A continuous surface route must remain jumpable at settlement borders.
        for _ in range(2):
            for x in range(1, self.width):
                self.surface_height[x] = min(self.surface_height[x], self.surface_height[x - 1] + TILE_SIZE)
            for x in range(self.width - 2, -1, -1):
                self.surface_height[x] = min(self.surface_height[x], self.surface_height[x + 1] + TILE_SIZE)
        for x in range(2, self.width - 2):
            if self.is_in_village(x):
                continue
            if abs(x - self.width // 2) > 3 and random.random() < .018:
                self.generate_mine(x, self.surface_height[x] // TILE_SIZE)
            if self.surface_height[x] > int(WORLD_HEIGHT * .7) * TILE_SIZE:
                self.water_columns.add(x)
        for x in range(self.width):
            y = self.get_surface_y(x)
            if not self.is_in_village(x):
                self.decor_spawner.spawn_random(x * TILE_SIZE + TILE_SIZE // 2, y)
                biome = self.get_biome_settings(self.column_biomes[x])
                if random.random() < biome['tree_spawn_chance']:
                    path = biome.get('tree', biome.get('tree1', TREE_IMAGE))
                    tree = Tree(x * TILE_SIZE, 0, path)
                    tree.rect.midbottom = (x * TILE_SIZE + TILE_SIZE // 2, y)
                    self.objects.add(tree)
        self.ensure_chunks(self.get_player_spawn_point()[0])

    def generate_chunk(self, index):
        if index in self.chunks:
            return self.chunks[index]
        tiles = []
        for x in range(max(0, index * self.CHUNK_SIZE), min(self.width, (index + 1) * self.CHUNK_SIZE)):
            biome = self.get_biome_settings(self.column_biomes[x])
            ground = self.surface_height[x] // TILE_SIZE
            water_level = int(WORLD_HEIGHT * .7)
            start = min(ground, water_level) if x in self.water_columns else ground
            for y in range(start, WORLD_HEIGHT):
                prefix = 'top' if y == ground else 'ground'
                path = biome.get(prefix + '_image', biome.get(prefix + '_image1', GROUND_TILE_IMAGE))
                kind = 'grass' if y == ground else 'ground'
                if y < ground:
                    path, kind = WATER_GRASS_IMAGE if y == water_level else WATER_GROUND_IMAGE, 'water'
                elif y >= ground + 2 and (x, y) in self.caves and not self.is_in_village(x):
                    path = biome.get('cave_image', biome.get('cave_image1', CAVE_TILE_IMAGE))
                    kind = 'cave'
                tile = Tile(x * TILE_SIZE, y * TILE_SIZE, self.tile_images[path],
                            kind)
                tiles.append(tile)
        self.chunks[index] = tiles
        self.tiles.add(tiles)
        return tiles

    def ensure_chunks(self, world_x, other_positions=()):
        center = max(0, min((self.width - 1) // self.CHUNK_SIZE,
                           int(world_x) // (TILE_SIZE * self.CHUNK_SIZE)))
        needed = set(range(max(0, center - self.ACTIVE_RADIUS),
                           min((self.width - 1) // self.CHUNK_SIZE, center + self.ACTIVE_RADIUS) + 1))
        for position in other_positions:
            other = max(0, min((self.width - 1) // self.CHUNK_SIZE,
                              int(position) // (TILE_SIZE * self.CHUNK_SIZE)))
            needed.update(range(max(0, other - self.ACTIVE_RADIUS),
                                min((self.width - 1) // self.CHUNK_SIZE, other + self.ACTIVE_RADIUS) + 1))
        for index in sorted(needed):
            self.generate_chunk(index)
        for index in list(self.chunks):
            if index not in needed:
                self.tiles.remove(self.chunks.pop(index))

    def collision_tiles(self, rect):
        # A small rectangle query avoids scanning the entire active terrain.
        area = rect.inflate(TILE_SIZE * 2, TILE_SIZE * 2)
        first = max(0, area.left // (TILE_SIZE * self.CHUNK_SIZE))
        last = min((self.width - 1) // self.CHUNK_SIZE,
                   area.right // (TILE_SIZE * self.CHUNK_SIZE))
        return [tile for index in range(first, last + 1)
                for tile in self.generate_chunk(index) if tile.rect.colliderect(area)]

    def get_top_solid_tile_pos(self, world_x):
        x = max(0, min(self.width - 1, int(world_x) // TILE_SIZE))
        return x * TILE_SIZE, self.surface_height[x]

    def add_enemy(self, enemy):
        self.enemies.add(enemy)

    def recalculate_surface(self):
        # Heights are authoritative metadata, including unloaded chunks.
        return self.surface_height

    def spawn_all_settlements(self, scaled_tile_images, mix_value, biome_value):
        for settlement in self.settlements:
            self.spawn_full_settlement(
                settlement["x"],
                settlement["faction"],
                settlement["type"],
                scaled_tile_images,
                mix_value,
                biome_value
            )

    def flatten_area(self, center_x, width, scaled_tile_images, mix_value, biome_value):
        columns = range(max(0, center_x - width), min(self.width, center_x + width + 1))
        heights = [self.surface_height[x] for x in columns]
        if not heights:
            return None
        flat_y = round(sum(heights) / len(heights) / TILE_SIZE) * TILE_SIZE
        for x in columns:
            self.surface_height[x] = flat_y
        return flat_y

    def spawn_full_settlement(self, center_x, faction, settlement_type, scaled_tile_images, mix_value, biome_value):

        ranint = random.randint(1, 2)

        schemes = {
            ('human', 'city'): [
                "assets/images/objects/gates1.png",
                "assets/images/objects/home_1.png",
                "assets/images/objects/home_2.png",
                "assets/images/objects/home_3.png",
                "assets/images/objects/forge.png" if ranint == 1 else "assets/images/objects/watchtower.png",
                "assets/images/objects/kingdom.png",
                "assets/images/objects/watchtower.png" if ranint == 1 else "assets/images/objects/forge.png",
                "assets/images/objects/home_4.png",
                "assets/images/objects/home_5.png",
                "assets/images/objects/home_6.png",
                "assets/images/objects/gates2.png",
            ],
            ('monster', 'city'): [
                "assets/images/objects/gates1.png",
                "assets/images/objects/home_e_1.png",
                "assets/images/objects/home_e_2.png",
                "assets/images/objects/home_e_3.png",
                "assets/images/objects/kingdom.png",
                "assets/images/objects/home_e_4.png",
                "assets/images/objects/home_e_5.png",
                "assets/images/objects/home_e_6.png",
                "assets/images/objects/gates2.png",
            ],
            ('human', 'village'): [
                "assets/images/objects/home_1.png",
                "assets/images/objects/home_2.png",
                "assets/images/objects/home_3.png",
                "assets/images/objects/home_4.png",
            ],
            ('monster', 'village'): [
                "assets/images/objects/home_e_1.png",
                "assets/images/objects/home_e_2.png",
                "assets/images/objects/home_e_3.png",
            ],
        }

        scheme = schemes[(faction, settlement_type)]

        BUILDING_SIZES = {
            "gates1.png": (2, 3),
            "gates2.png": (2, 3),

            "home_1.png": (4, 5),
            "home_2.png": (4, 5),
            "home_3.png": (3, 3),
            "home_4.png": (3, 4),
            "home_5.png": (3, 3),
            "home_6.png": (4, 5),

            "home_e_1.png": (3, 3),
            "home_e_2.png": (4, 4),
            "home_e_3.png": (4, 5),
            "home_e_4.png": (3, 5),
            "home_e_5.png": (4, 5),
            "home_e_6.png": (4, 5),

            "forge.png": (6, 3),
            "watchtower.png": (4, 5),
            "kingdom.png": (9, 5),
        }
        total_width = sum(
            BUILDING_SIZES[p.split("/")[-1]][0]
            for p in scheme
        )

        self.flatten_area(center_x, total_width // 2 + len(scheme) + 2, scaled_tile_images, mix_value, biome_value)
        self.recalculate_surface()

        layout_width = total_width + len(scheme) - 1
        start_x = max(1, min(self.width - layout_width - 1, center_x - layout_width // 2))
        cursor_x = start_x

        for image_path in scheme:
            image_name = image_path.split("/")[-1]
            size_x, size_y = BUILDING_SIZES.get(image_name, (5, 5))

            surface_y = self.get_surface_y(cursor_x + size_x // 2)
            if surface_y is None:
                cursor_x += size_x + 1
                continue
            if faction == 'human':
                if "kingdom.png" in image_path:
                    house = CastleEntrance(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="castle"
                    )
                elif "forge.png" in image_path:
                    house = Forge(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="forge"
                    )
                elif "watchtower.png" in image_path:
                    house = MageTower(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="watchtower"
                    )
                elif 'gates1.png' in image_path:
                    house = Grates(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="gates"
                    )
                elif 'gates2.png' in image_path:
                    house = Grates(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="gates"
                    )
                else:
                    house = House(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="house"
                    )
            else:
                if "kingdom.png" in image_path:
                    house = EnemyCastleEntrance(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="enemy_castle"
                    )
                else:
                    house = Grates(
                        0, 0,
                        image_path,
                        size_x,
                        size_y,
                        house_type="house"
                    )


            house.rect.left = cursor_x * TILE_SIZE
            house.rect.bottom = surface_y

            self.objects.add(house)

            if faction == 'human':
                npc = NPC(
                    house.rect.centerx,
                    house.rect.bottom - 60,
                    ["Привет, путник.", "Будь осторожен за городом."]
                )
                self.objects.add(npc)


            cursor_x += size_x + 1

    def get_biome_at_world_x(self, world_x: int) -> str:
        tile_x = world_x // TILE_SIZE
        return self.biome_map.get(tile_x, "classic")

    def generate_mine(self, start_x, start_y):
        depth = random.randint(25, 45)
        ran = random.randint(2, 5)
        for i in range(ran):
            x = start_x + i
            y = start_y
            for _ in range(depth):
                self._set_cave(x, y)

                if random.random() < 0.3:
                    x += random.choice([-1, 0, 1])
                    x = max(1, min(self.width - 2, x))

                if random.random() < 0.2:
                    self.generate_tunnel(x, y)

                y += 1

    def generate_tunnel(self, x, y):
        length = random.randint(4, 10)
        direction = random.choice([-1, 1])

        for i in range(length):
            nx = x + i * direction
            if 0 < nx < self.width - 1:
                self._set_cave(nx, y)

                if random.random() < 0.3:
                    self._set_cave(nx, y + 1)

    def generate_lake(self, cx, cy, radius=4):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    self._set_cave(cx + dx, cy + dy)
                    self.lakes.add((cx + dx, cy + dy))

    def _set_cave(self, x, y):
        key = (x, y)
        self.caves.add(key)

    def spawn_on_surface(self, obj, x):
        surface_y = self.get_surface_y(x)
        if surface_y is None:
            return False

        obj.rect.midbottom = (
            x * TILE_SIZE + TILE_SIZE // 2,
            surface_y
        )
        self.objects.add(obj)
        return True

    def get_surface_y(self, x):
        return self.surface_height.get(x)

    def add_item_on_ground(self, item):
        self.items_on_ground.add(item)

    def is_spawn_point_valid(self, x, y):
        for obj in self.objects:
            if abs(obj.rect.x - x) < TILE_SIZE * 2:
                return False
        return True

    def is_in_human_settlement(self, x):
        for s in self.settlements:
            if s["faction"] == "human":
                if abs(s["x"] - x) < 30:
                    return True
        return False

    def get_biome_settings(self, biome_value):
        if biome_value < 0.4:
            return BIOME_SETTINGS['forest']
        elif biome_value < 0.45:
            return BIOME_SETTINGS['forest_winter']
        elif biome_value < 0.5:
            return BIOME_SETTINGS['winter']
        elif biome_value < 0.55:
            return BIOME_SETTINGS['winter_field']
        elif biome_value < 0.6:
            return BIOME_SETTINGS['field']
        elif biome_value < 0.65:
            return BIOME_SETTINGS['field_desert']
        elif biome_value < 0.7:
            return BIOME_SETTINGS['desert']
        elif biome_value < 0.75:
            return BIOME_SETTINGS['desert_forest']
        else:
            return BIOME_SETTINGS['forest']

    def is_in_village(self, x):
        for s in self.settlements:
            if s["type"] == "village" or s["type"] == "city":
                if abs(s["x"] - x) < 15:
                    return True
        return False

    def draw(self, surface, offset):
        viewport = surface.get_rect().move(-offset.x, -offset.y)
        surface.blits([(tile.image, (tile.rect.x + offset.x, tile.rect.y + offset.y))
                      for tile in self.tiles if viewport.colliderect(tile.rect)])
        for obj in self.objects:
            if viewport.colliderect(obj.rect):
                obj.draw(surface, offset)






class Decor(pygame.sprite.Sprite):
    def __init__(self, x, y, image, fif=True):
        super().__init__()
        self.image_path = image if fif else None

        if fif:
            self.image = load_image(image)
        else:
            self.image = image

        self.rect = self.image.get_rect(midbottom=(x, y))

    def serialize(self):
        return {
            "type": self.__class__.__name__,
            "x": self.rect.midbottom[0],
            "y": self.rect.midbottom[1],
            "image": self.image_path,
            "surface_bounds": tuple(self.surface_bounds) if hasattr(self, "surface_bounds") else None
        }

    def update(self, dt):
        pass

    def draw(self, surface, offset):
        previous_clip = surface.get_clip()
        bounds = getattr(self, 'surface_bounds', None)
        if bounds is not None:
            surface.set_clip(previous_clip.clip(bounds.move(offset.x, offset.y)))
        surface.blit(self.image, (self.rect.x + offset.x, self.rect.y + offset.y))
        surface.set_clip(previous_clip)



import math

class SwayDecor(Decor):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)

        self.original_image = self.image

        self.anchor = pygame.Vector2(self.rect.midbottom)

        self.angle = 0.0
        self.angular_velocity = 0.0

        self.tip_angle = 0.0
        self.tip_velocity = 0.0

        self.max_angle = random.uniform(18, 35)
        self.stiffness = random.uniform(0.025, 0.045)
        self.damping = random.uniform(0.90, 0.96)

        self.tip_stiffness = 0.035
        self.tip_damping = 0.82

        self.wind_phase = random.uniform(0, 1000)
        self.wind_strength = random.uniform(0.6, 1.3)

        self.height = self.rect.height
    def serialize(self):
        data = super().serialize()
        data['x'], data['y'] = self.anchor
        data.update({
            "angle": self.angle,
            "angular_velocity": self.angular_velocity,
            "tip_angle": self.tip_angle,
            "tip_velocity": self.tip_velocity,
            "wind_phase": self.wind_phase,
            "wind_strength": self.wind_strength,
        })
        return data

    def push(self, force):
        self.angular_velocity += force

    def update(self, dt):
        t = pygame.time.get_ticks() * 0.001

        wind = (
            math.sin(t * 0.6 + self.wind_phase) +
            math.sin(t * 1.2 + self.wind_phase * 0.7) * 0.6
        ) * self.wind_strength * 2

        self.angular_velocity += wind * 0.08

        self.angular_velocity -= self.angle * self.stiffness
        self.angular_velocity *= self.damping
        self.angle += self.angular_velocity
        self.angle = max(-self.max_angle, min(self.max_angle, self.angle))

        self.tip_velocity += (self.angle - self.tip_angle) * self.tip_stiffness
        self.tip_velocity *= self.tip_damping
        self.tip_angle += self.tip_velocity

        final_angle = self.angle * 0.4 + self.tip_angle * 1.1

        rotated = pygame.transform.rotate(self.original_image, final_angle)

        offset = pygame.Vector2(
            0,
            self.original_image.get_height() // 2
        ).rotate(-final_angle)

        self.image = rotated
        self.rect = self.image.get_rect(
            center=self.anchor - offset
        )



def load_first_frame(path, frames=7):
    sheet = pygame.image.load(path).convert_alpha()
    w = sheet.get_width() // frames
    h = sheet.get_height()
    frame = pygame.Surface((w, h), pygame.SRCALPHA)
    frame.blit(sheet, (0, 0), (0, 0, w, h))
    return frame

class AnimatedDecor(Decor):
    def __init__(self, x, y, sprite_sheet, frames=7):
        self.sprite_sheet = sprite_sheet
        self.frames = frames

        image = load_first_frame(sprite_sheet, frames)
        super().__init__(x, y, image, fif=False)

    def serialize(self):
        return {
            "type": self.__class__.__name__,
            "x": self.rect.midbottom[0],
            "y": self.rect.midbottom[1],
            "image": self.sprite_sheet,
            "frames": self.frames
        }


class EffectDecor(Decor):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
        self.spawn_timer = random.uniform(3, 8)

    def update(self, dt):
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = random.uniform(3, 8)
            self.rect.bottom = getattr(self, "surface_bounds", self.rect).bottom




class DecorSpawner:
    def __init__(self, world):
        self.world = world

    def spawn_random(self, x, y, location="world"):
        cfg = DECOR_REGISTRY[location]
        x += random.randint(-16, 16)
        tx = max(0, min(self.world.width - 1, int(x) // TILE_SIZE))
        y = self.world.get_surface_y(tx)
        bounds = pygame.Rect(tx * TILE_SIZE, y - TILE_SIZE, TILE_SIZE, TILE_SIZE)

        r = random.random()

        if r < 0.85:
            group = cfg["sway"]["grass"]
            decor = SwayDecor(x, y, random.choice(group))

        elif r < 0.95:
            group = random.choice([
                cfg["sway"].get("sungrass", []),
                cfg["sway"].get("seno", []),
            ])
            if group:
                decor = SwayDecor(x, y, random.choice(group))
            else:
                decor = None

        elif r < 0.99:
            group = random.choice([
                cfg["sway"].get("grasses", []),
            ])
            if group:
                decor = Decor(x, y, random.choice(group))
            else:
                decor = Decor(x, y, random.choice(cfg["static"]["rock"]))

        else:
            if cfg.get("animated"):
                decor = AnimatedDecor(x, y, random.choice(cfg["animated"]))
            else:
                decor = Decor(x, y, random.choice(cfg["static"]["all"]))

        if decor:
            decor.surface_bounds = bounds
            self.world.objects.add(decor)
