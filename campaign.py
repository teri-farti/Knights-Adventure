"""Small serializable story state shared by combat, the king and save files."""
class Campaign:
    OBJECTIVES = (
        "Посетите короля в замке столицы (E у входа).",
        "Защитите тракт: победите трёх врагов.",
        "Найдите ведьму у древнего камня в середине мира.",
        "Вернитесь к королю: печать ведьмы разрушена.",
        "Идите на запад, во вражеский замок. Победите Хранителя.",
        "Хранитель повержен. Выйдите из зала и выберите судьбу печати.",
        "Рассвет вернулся в королевство. Приключение завершено.",
    )

    def __init__(self, data=None):
        data = data or {}
        self.stage = data.get('stage', 0)
        self.kills = data.get('kills', 0)
        self.witch_defeated = data.get('witch_defeated', False)
        self.ending = data.get('ending')

    @property
    def objective(self):
        return self.OBJECTIVES[min(self.stage, len(self.OBJECTIVES) - 1)]

    def to_dict(self):
        return dict(stage=self.stage, kills=self.kills,
                    witch_defeated=self.witch_defeated, ending=self.ending)

    def enemy_killed(self, kind):
        if kind == 'vedm':
            self.witch_defeated = True
        if self.stage == 1:
            self.kills += 1
            if self.kills >= 3:
                self.stage = 3 if self.witch_defeated else 2
        if self.stage == 2 and self.witch_defeated:
            self.stage = 3

    def talk_to_king(self):
        if self.stage == 0:
            self.stage = 1
            return ["Король: Тракт опустел. Ночью из западного замка слышен колокол.",
                    "Защитите путников от трёх налётчиков. Тогда мы узнаем, кто ведёт их."]
        if self.stage == 3:
            self.stage = 4
            return ["Король: Ведьма питала печать страхом. Теперь путь в западный замок открыт.",
                    "Хранитель когда-то защищал нас. Колокол подчинил его волю.",
                    "Его удар выдаёт красная вспышка. Отступайте, а волну перепрыгивайте.",
                    "После победы решите: уничтожить печать или сохранить её силу."]
        return ["Король: У королевства ещё есть надежда.", self.objective]
