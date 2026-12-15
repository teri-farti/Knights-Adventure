"""Readable constellation-style progression, with persistent real skill levels."""
from localization import Font, t as tr, UserText, fit_image
import math
import random
import pygame
from settings import FONT_PATH, SCREEN_WIDTH, SCREEN_HEIGHT
from panels import label, button


class SkillTreeState:
    def __init__(self, game):
        self.game = game
        self.font = Font(FONT_PATH, 17)
        self.small = Font(FONT_PATH, 14)
        self.title = Font(FONT_PATH, 32)
        self.reset()
        rng = random.Random(72)
        self.stars = [(rng.randrange(900), rng.randrange(90, 660), rng.choice((1, 1, 2))) for _ in range(95)]

    def reset(self):
        self.skills = {}
        self.positions = {}
        self.selected = None
        self.time = 0
        self.tree_growth = 0
        self.roots = []
        self.upgrade_rect = pygame.Rect(952, 550, 265, 50)
        self.back_rect = pygame.Rect(35, 641, 160, 42)
        self.message = ''

    def get_class(self, skills):
        self.skills = {s.id: s for s in skills}
        # Replace unfinished placeholder effects with explicit, useful passive bonuses.
        for skill in skills:
            if skill.effect is None:
                if 'stamina' in skill.id or 'regen' in skill.id:
                    skill.description = '+20 к запасу выносливости'
                    skill.effect = lambda p: setattr(p, 'max_stamina', p.max_stamina + 20)
                elif any(x in skill.id for x in ('block', 'parry', 'evade', 'root', 'freeze', 'smoke')):
                    skill.description = '+2 к броне: меньше входящего урона'
                    skill.effect = lambda p: setattr(p, 'armor', p.armor + 2)
                else:
                    skill.description = '+10% урона всеми атаками'
                    skill.effect = lambda p: setattr(p, 'damage_multiplier', getattr(p, 'damage_multiplier', 1) + .1)
            elif skill.id.endswith('bleed') or skill.id.endswith('rage'):
                skill.description = '+15% урона всеми атаками'
                skill.effect = lambda p: setattr(p, 'damage_multiplier', getattr(p, 'damage_multiplier', 1) + .15)
            if skill.id.startswith('form_'):
                form = skill.id[5:]
                skill.description = 'Форма героя: +20% урона и +30 здоровья'
                def apply_form(p, form=form):
                    p.form = form
                    p.damage_multiplier = getattr(p, 'damage_multiplier', 1) + .2
                    p.max_health += 30
                skill.effect = apply_form
                skill.choice_group = 'hero_form'
        depth = {}
        def rank(skill):
            if skill.id not in depth:
                depth[skill.id] = 1 + max((rank(self.skills[r]) for r in skill.requires), default=-1)
            return depth[skill.id]
        for skill in skills:
            rank(skill)
        for level in sorted(set(depth.values())):
            group = sorted([s for s in skills if depth[s.id] == level], key=lambda s: s.pos.x)
            for index, skill in enumerate(group):
                y = 340 if len(group) == 1 else 185 + index * 310 / (len(group) - 1)
                self.positions[skill.id] = pygame.Vector2(100 + level * 142, y)
                skill.grow = 1
        self.selected = 'core_1' if 'core_1' in self.skills else next(iter(self.skills), None)

    def save_tree_state(self):
        return {'levels': {key: skill.level for key, skill in self.skills.items()},
                'unlocked_skills': list(self.game.player.unlocked_skills),
                'grown_skills': list(self.skills), 'tree_growth': self.tree_growth}

    def load_tree_state(self, data):
        data = data or {}
        unlocked = set(data.get('unlocked_skills', []))
        for key, skill in self.skills.items():
            skill.level = min(skill.max_level, int(data.get('levels', {}).get(key, key in unlocked)))
            if skill.level and skill.choice_group:
                for other in self.skills.values():
                    if other.choice_group == skill.choice_group and other is not skill:
                        other.disabled = True
        self.game.player.unlocked_skills = {key for key, skill in self.skills.items() if skill.level}

    def upgrade(self):
        skill = self.skills.get(self.selected)
        player = self.game.player
        if not skill or skill.disabled or not skill.can_unlock(player, player.unlocked_skills):
            self.message = 'Нужны очки навыков и предыдущие умения.'
            return False
        skill.unlock(player, self.skills)
        player.run_speed = player.speed * 1.4
        player.def_speed = player.speed * .4
        player.unlocked_skills.add(skill.id)
        self.tree_growth += 1
        self.message = 'Умение изучено'
        return True

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(self.game.previous_game_state)
            elif event.key == pygame.K_RETURN:
                self.upgrade()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = pygame.Vector2(event.pos[0] / self.game.scale_x, event.pos[1] / self.game.scale_y)
            if self.back_rect.collidepoint(pos):
                self.game.change_state(self.game.previous_game_state)
            elif self.upgrade_rect.collidepoint(pos):
                self.upgrade()
            else:
                for key, point in self.positions.items():
                    if point.distance_to(pos) < 33:
                        self.selected = key
                        self.message = ''
                        break

    def update(self):
        self.time += self.game.dt

    def text_lines(self, surface, text, pos, width=250):
        text = tr(text)
        x, y = pos
        line = ''
        for word in text.split():
            if self.font.size(line + ' ' + word)[0] > width and line:
                label(surface, self.font, line, (x, y))
                line, y = word, y + 27
            else:
                line = (line + ' ' + word).strip()
        label(surface, self.font, line, (x, y))
        return y + 27

    def draw(self, surface):
        surface.fill((10, 17, 29))
        for x, y, radius in self.stars:
            pygame.draw.circle(surface, (49, 67, 87), (x, y), radius)
        label(surface, self.small, tr('ПУТЬ ГЕРОЯ / ') + self.game.player.player_class, (36, 24), (124, 160, 184))
        label(surface, self.title, 'СОЗВЕЗДИЕ НАВЫКОВ', (36, 49), (231, 210, 164))
        pygame.draw.line(surface, (57, 78, 99), (36, 105), (884, 105))
        for skill in self.skills.values():
            end = self.positions[skill.id]
            for requirement in skill.requires:
                start = self.positions[requirement]
                learned = self.skills[requirement].unlocked()
                points = []
                for i in range(25):
                    fraction = i / 24
                    u = 1 - fraction
                    control = (end.x - start.x) * .55
                    points.append(u**3 * start + 3*u*u*fraction*(start + pygame.Vector2(control, 0))
                                  + 3*u*fraction*fraction*(end - pygame.Vector2(control, 0)) + fraction**3 * end)
                pygame.draw.lines(surface, (40, 58, 76), False, points, 7)
                pygame.draw.lines(surface, (171, 146, 98) if learned else (65, 87, 107), False, points, 2)
        for key, skill in self.skills.items():
            point = self.positions[key]
            unlocked = skill.unlocked()
            available = skill.can_unlock(self.game.player, self.game.player.unlocked_skills) and not skill.disabled
            color = (227, 192, 116) if unlocked else ((109, 207, 204) if available else (93, 113, 137))
            radius = 27 if skill.is_start or skill.skill_type == 'form' else 22
            if key == self.selected:
                pygame.draw.circle(surface, (68, 96, 123), point, radius + 9, 2)
            pygame.draw.circle(surface, (20, 32, 48), point, radius)
            pygame.draw.circle(surface, color, point, radius, 2)
            # Geometric runes keep every node distinct without loading more images.
            sides = 6 if skill.skill_type == 'form' else 4
            rune = [point + pygame.Vector2(math.cos(i*math.tau/sides), math.sin(i*math.tau/sides))*10 for i in range(sides)]
            pygame.draw.polygon(surface, color, rune, 2)
            if unlocked:
                pygame.draw.circle(surface, color, point, 4)
            words = tr(skill.name).split()
            lines = ['']
            for word in words:
                if self.small.size(lines[-1] + ' ' + word)[0] > 130:
                    lines.append(word)
                else:
                    lines[-1] = (lines[-1] + ' ' + word).strip()
            for i, line in enumerate(lines):
                image = self.small.render(line, True, color)
                surface.blit(image, image.get_rect(center=(point.x, point.y + radius + 20 + i*18)))
        panel = pygame.Rect(923, 24, 326, 672)
        pygame.draw.rect(surface, (19, 30, 45), panel, border_radius=16)
        pygame.draw.rect(surface, (66, 88, 108), panel, 1, border_radius=16)
        p = self.game.player
        label(surface, self.small, 'ВАШ ПРОГРЕСС', (950, 53), (146, 174, 193))
        label(surface, self.title, f'{p.skill_points} очков', (950, 83), (231, 210, 164))
        label(surface, self.font, f'Уровень {p.level} • опыт {p.exp}/{p.exp_to_next_level}', (950, 131))
        skill = self.skills.get(self.selected)
        if skill:
            self.text_lines(surface, skill.name.upper(), (950, 207))
            y = self.text_lines(surface, skill.description, (950, 291))
            if skill.requires:
                y = self.text_lines(surface, tr('Требуется: ') + ', '.join(tr(self.skills[r].name) for r in skill.requires), (950, max(385, y + 20)))
            status = 'Изучено' if skill.unlocked() else ('Другой путь выбран' if skill.disabled else f'Стоимость: {skill.cost}')
            label(surface, self.font, status, (950, 505), (231, 210, 164))
            button(surface, self.font, self.upgrade_rect, 'Изучено' if skill.unlocked() else 'Изучить • Enter')
        self.text_lines(surface, self.message or 'Выберите узел, чтобы увидеть его эффект.', (950, 622))
        button(surface, self.font, self.back_rect, 'Назад • Esc')
