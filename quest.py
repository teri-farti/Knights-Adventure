#quest.py
import pygame

from effects import *
from settings import *
import math
import random
from item import Item
from objects import *
class QuestManager:
    def __init__(self, player):
        self.player = player
        self.active_quests = []
        self.completed_quests = []

    def add(self, quest):
        if quest.id not in [q.id for q in self.active_quests + self.completed_quests]:
            self.active_quests.append(quest)

    def handle_event(self, event):
        for quest in self.active_quests[:]:
            quest.update(event)
            if quest.is_completed():
                quest.give_reward(self.player)
                self.completed_quests.append(quest)
                self.active_quests.remove(quest)

                if hasattr(getattr(self.player, "game", None), "king"):
                    king = self.player.game.king
                    if king.current_quest_id == quest.id:
                        king.current_quest_id = None
                        king.story_index += 1




class Quest:
    def __init__(self, quest_id, title, description, reward):
        self.id = quest_id
        self.title = title
        self.description = description
        self.reward = reward

        self.completed = False
        self.progress = 0
        self.required = 1

    def update(self, event):
        pass

    def is_completed(self):
        return self.progress >= self.required

    def give_reward(self, player):
        player.coins += self.reward.get("coins", 0)
        player.exp += self.reward.get("exp", 0)

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.__class__.__name__,
            "progress": self.progress,
            "required": self.required,
            "data": self.__dict__,
        }

    @staticmethod
    def from_dict(data):
        if data["type"] == "KillQuest":
            q = KillQuest(
                data["data"]["id"],
                data["data"]["enemy_type"],
                data["required"],
                data["data"]["reward"]
            )
        else:
            q = FetchQuest(
                data["data"]["id"],
                data["data"]["item_id"],
                data["required"],
                data["data"]["reward"]
            )

        q.progress = data["progress"]
        return q

class KillQuest(Quest):
    def __init__(self, quest_id, enemy_type, amount, reward):
        super().__init__(
            quest_id,
            "Истребление врагов",
            f"Убить {amount} врагов",
            reward
        )
        self.enemy_type = enemy_type
        self.required = amount

    def update(self, event):
        if event["type"] == "enemy_killed" and (self.enemy_type == "all" or event.get("enemy_type") == self.enemy_type):
            self.progress += 1

class FetchQuest(Quest):
    def __init__(self, quest_id, item_id, amount, reward):
        super().__init__(
            quest_id,
            "Доставка предметов",
            f"Принести {amount}x {item_id}",
            reward
        )
        self.item_id = item_id
        self.required = amount

    def update(self, event):
        if event["type"] == "item_collected":
            if event["item_id"] == self.item_id:
                self.progress = event["count"]
