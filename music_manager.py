import pygame
from settings import *


class MusicManager:
    def __init__(self):
        self.current_music = None
        self.current_volume = 0.5
        pygame.mixer.music.set_volume(self.current_volume)

        self.music_volume = 0.5
        self.sfx_volume = 0.5
        self.sfx = {}

        pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)

        try:
            self.button_click_sfx = pygame.mixer.Sound(SFX_BUTTON_CLICK)
            self.button_click_sfx.set_volume(self.sfx_volume)
            self.sfx["button_click"] = self.button_click_sfx
        except pygame.error as e:
            print(f"Ошибка загрузки SFX кнопки (click): {e}. Звук будет отключен.")
            self.button_click_sfx = None

        try:
            self.menu_hover_sfx = pygame.mixer.Sound(SFX_MENU_HOVER)
            self.menu_hover_sfx.set_volume(self.sfx_volume)
            self.sfx["menu_hover"] = self.menu_hover_sfx
        except pygame.error as e:
            print(f"Ошибка загрузки SFX кнопки (hover): {e}. Звук будет отключен.")
            self.menu_hover_sfx = None

    def play_music(self, music_path, loop=-1):
        if not pygame.mixer.music.get_busy() or self.current_music != music_path:
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(loop)
                self.current_music = music_path
                print(f"Playing music: {music_path}")
            except pygame.error as e:
                print(f"Ошибка загрузки или воспроизведения музыки '{music_path}': {e}. Музыка будет отключена.")
                self.current_music = None

    def stop_music(self):
        pygame.mixer.music.stop()
        self.current_music = None

    def fade_out_current_music(self, duration=1000):
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.fadeout(duration)

    def handle_fade_event(self, event):
        if event.type == pygame.USEREVENT + 1:
            self.current_music = None

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sfx.values():
            sound.set_volume(self.sfx_volume)

    def play_button_click(self):
        if self.button_click_sfx:
            self.button_click_sfx.play()

    def play_menu_hover(self):
        if self.menu_hover_sfx:
            self.menu_hover_sfx.play()