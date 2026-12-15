"""Presentation-only localization. Save IDs, gameplay rules and user text stay unchanged."""
import json
import re
import weakref
from pathlib import Path
import pygame
from runtime_paths import data_directory

PREFERENCES_PATH = data_directory() / 'preferences.json'
CATALOG_PATH = Path(__file__).parent / 'locales' / 'en.json'
_language = 'ru'
_rendered = weakref.WeakKeyDictionary()
_catalog = None
_patterns = None


class UserText(str):
    """Names, filenames, input fields and chat must not be translated."""


def get_language():
    return _language


def set_language(language, persist=False):
    global _language
    if language not in ('ru', 'en'):
        raise ValueError('Unsupported language')
    if persist:
        data = {'language': language}
        temporary = PREFERENCES_PATH.with_suffix('.tmp')
        temporary.write_text(json.dumps(data, indent=2), encoding='utf-8')
        temporary.replace(PREFERENCES_PATH)
    _language = language


def load_preferences():
    try:
        data = json.loads(PREFERENCES_PATH.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Invalid preferences')
        set_language(data.get('language', 'ru'))
    except (OSError, ValueError, TypeError):
        set_language('ru')


def catalog():
    global _catalog, _patterns
    if _catalog is None:
        _catalog = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
        _patterns = []
        for source, target in _catalog.items():
            if re.search(r'\{\d+\}', source):
                parts = re.split(r'(\{\d+\})', source)
                keys = [part[1:-1] for part in parts if re.fullmatch(r'\{\d+\}', part)]
                regex = ''.join('(.+?)' if re.fullmatch(r'\{\d+\}', part) else re.escape(part) for part in parts)
                _patterns.append((re.compile('^' + regex + '$', re.DOTALL), keys, target))
        _patterns.sort(key=lambda row: len(row[0].pattern), reverse=True)
    return _catalog


def t(text):
    if isinstance(text, UserText) or _language == 'ru' or not isinstance(text, str):
        return text
    if not re.search('[А-Яа-яЁё]', text):
        return text
    entries = catalog()
    if text in entries:
        return entries[text]
    # Uppercase headings are created from the same localized skill and item names.
    if text.isupper():
        match = next((target for source, target in entries.items() if source.upper() == text), None)
        if match is not None:
            return match.upper()
    for pattern, keys, target in _patterns:
        match = pattern.fullmatch(text)
        if match:
            values = {key: t(value) for key, value in zip(keys, match.groups())}
            return re.sub(r'\{(\d+)\}', lambda m: values[m[1]], target)
    return text


class Font:
    """Localized font at the UI boundary; pygame's global font API is untouched."""
    def __init__(self, path, size):
        self.native = pygame.font.Font(path, size)

    def __getattr__(self, name):
        return getattr(self.native, name)

    def size(self, text):
        return self.native.size(t(text))

    def render(self, text, antialias, color, background=None, wraplength=0):
        image = self.native.render(t(text), antialias, color, background, wraplength=wraplength)
        _rendered[image] = (self, text, antialias, color, background, wraplength)
        return image


def refresh_cached_text(game):
    """Refresh pre-rendered menu titles without resetting gameplay or form inputs."""
    states = list(game.states.values()) + [game.current_state, game.previous_state]
    for state in states:
        if state is None:
            continue
        for name, value in list(vars(state).items()):
            if isinstance(value, pygame.Surface) and value in _rendered:
                args = _rendered[value]
                image = args[0].render(*args[1:])
                setattr(state, name, image)
                rect_name = name.replace('_text', '_rect')
                if hasattr(state, rect_name):
                    rect = getattr(state, rect_name)
                    if isinstance(rect, pygame.Rect):
                        setattr(state, rect_name, image.get_rect(center=rect.center))


def fit_image(image, width, height=None):
    height = height or image.get_height()
    scale = min(1, width / max(1, image.get_width()), height / max(1, image.get_height()))
    return pygame.transform.smoothscale(image, (max(1, int(image.get_width()*scale)), max(1, int(image.get_height()*scale)))) if scale < 1 else image
