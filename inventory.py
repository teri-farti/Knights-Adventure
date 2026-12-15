from settings import ITEM_DATA, INVENTORY_NUM_SLOTS


class Inventory:
    def __init__(self, player):
        self.player = player
        self.slots = []
        self.max_slots = INVENTORY_NUM_SLOTS
        self.equipped = None

    def add_item(self, item_id, amount=1):
        if item_id not in ITEM_DATA or amount <= 0:
            return False
        data = ITEM_DATA[item_id]
        if item_id == 'gold_coin':
            self.player.coins += amount
            return True
        capacity = sum(data['max_stack'] - s[1] for s in self.slots if s and s[0] == item_id)
        capacity += (self.max_slots - sum(bool(s) for s in self.slots)) * data['max_stack']
        if capacity < amount:
            return False
        for i, slot in enumerate(self.slots):
            if slot and slot[0] == item_id:
                take = min(amount, data['max_stack'] - slot[1])
                self.slots[i] = (item_id, slot[1] + take)
                amount -= take
        while amount:
            take = min(amount, data['max_stack'])
            if None in self.slots:
                self.slots[self.slots.index(None)] = (item_id, take)
            else:
                self.slots.append((item_id, take))
            amount -= take
        return True

    def swap(self, source, target):
        if not (0 <= source < len(self.slots) and 0 <= target < self.max_slots):
            return
        self.slots.extend([None] * max(0, target + 1 - len(self.slots)))
        self.slots[source], self.slots[target] = self.slots[target], self.slots[source]

    def remove_item(self, item_id, amount=1):
        remaining = amount
        for i, slot in enumerate(self.slots):
            if slot and slot[0] == item_id:
                take = min(slot[1], remaining)
                self.slots[i] = (item_id, slot[1] - take) if slot[1] > take else None
                remaining -= take
                if not remaining:
                    break
        return amount - remaining

    def get_item_count(self, item_id):
        return sum(s[1] for s in self.slots if s and s[0] == item_id)

    def use_item(self, index):
        if not 0 <= index < len(self.slots) or not self.slots[index]:
            return False
        item_id, amount = self.slots[index]
        effect = ITEM_DATA[item_id].get('effect', {})
        kind = effect.get('type')
        if kind == 'player_buff' and 'damage_boost' in effect.get('value', {}):
            if self.equipped == item_id:
                return False
            bonus = effect['value']['damage_boost']
            self.player.attack_class_damage += bonus
            self.player.attacks_damage = {i: factor * self.player.attack_class_damage for i, factor in ((1, 1), (2, 3), (3, 5))}
            self.equipped = item_id
            return True
        resource = {'heal': 'health', 'restore_mana': 'mana', 'mana_regen': 'mana',
                    'restore_stamina': 'stamina'}.get(kind)
        if not resource or getattr(self.player, 'current_' + resource) >= getattr(self.player, 'max_' + resource):
            return False
        self.player.apply_effect(effect)
        self.slots[index] = (item_id, amount - 1) if amount > 1 else None
        return True
