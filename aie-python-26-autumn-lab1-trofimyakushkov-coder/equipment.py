"""Экипировка. Здесь ты пишешь новую систему.

Классы Item и Player трогать не надо: их держит остальной сервер, и менять
поля нельзя. Твоя работа — три функции внизу.
"""

SLOTS = ("head", "body", "right_hand", "left_hand", "ring_1", "ring_2")
HANDS = ("right_hand", "left_hand")


class Item:
    """Вещь. Класс достался от старой системы."""

    def __init__(self, name, slot, power=0, durability=100, level_req=1,
                 two_handed=False):
        self.name = name
        self.slot = slot
        self.power = power
        self.durability = durability
        self.level_req = level_req
        self.two_handed = two_handed

    def __bool__(self):
        # Валера: «удобно же — if item: значит вещь целая»
        return self.durability > 0

    def __repr__(self):
        return f"<{self.name} {self.slot} dur={self.durability}>"


class Player:
    def __init__(self, name, level=1, inventory=None, capacity=20):
        self.name = name
        self.level = level
        self.inventory = list(inventory) if inventory else []
        self.capacity = capacity
        self.slots = {slot: None for slot in SLOTS}

    def __repr__(self):
        return f"<{self.name} lvl={self.level} inv={len(self.inventory)}>"


def equip(player, item):
    """Надеть вещь из инвентаря. True — надели, False — не смогли."""
    before_item = []
    for smth_item in player.inventory:
        if smth_item not in before_item:
            before_item.append(smth_item)
    for smth_item in player.slots.values():
        if smth_item not in before_item and smth_item is not None:
            before_item.append(smth_item)
    before = len(before_item)
    if item.slot not in SLOTS:
        return False
    if player.level < item.level_req:
        return False
    if item not in player.inventory:
        return False
    if item.two_handed:
        right = player.slots["right_hand"]
        left = player.slots["left_hand"]
        old_wipon = 0
        if right is not None:
            old_wipon +=1
        if left is not None and left is not right:
            old_wipon +=1
        if len(player.inventory) - 1 + old_wipon > player.capacity:
            return False
        if right is not None:
            player.inventory.append(right)
        if left is not None and left is not right:
            player.inventory.append(left)
        player.inventory.remove(item)
        player.slots["right_hand"] = item
        player.slots["left_hand"] = item
    else:
        old = player.slots[item.slot]
        if old is not None:
            if len(player.inventory) >= player.capacity:
                return False
            player.inventory.append(old)
            if old.two_handed:
                player.slots["right_hand"] = None
                player.slots["left_hand"] = None
            else:
                player.slots[item.slot] = None
        player.inventory.remove(item)
        player.slots[item.slot] = item
    after_item = []
    for smth_item in player.inventory:
        if smth_item not in after_item:
            after_item.append(smth_item)
    for smth_item in player.slots.values():
        if smth_item not in after_item and smth_item is not None:
            after_item.append(smth_item)
    after = len(after_item)
    assert before == after, "Ошибка: кол-во items в начале и конце функции отличается"
    return True
    


def unequip(player, slot):
    """Снять вещь из слота в инвентарь. True — сняли, False — слот пуст."""
    before_item = []
    for smth_item in player.inventory:
        if smth_item not in before_item:
            before_item.append(smth_item)
    for smth_item in player.slots.values():
        if smth_item not in before_item and smth_item is not None:
            before_item.append(smth_item)
    before = len(before_item)
    if slot not in SLOTS:
        return False
    item = player.slots[slot]
    if item is None:
        return False
    if len(player.inventory) >= player.capacity:
        return False
    player.inventory.append(item)
    if item.two_handed:
        player.slots["right_hand"] = None
        player.slots["left_hand"]= None
    else:
        player.slots[slot] = None
    after_item = []
    for smth_item in player.inventory:
        if smth_item not in after_item:
            after_item.append(smth_item)
    for smth_item in player.slots.values():
        if smth_item not in after_item and smth_item is not None:
            after_item.append(smth_item)
    after = len(after_item)
    assert before == after, "Ошибка: кол-во items в начале и в конце функции отличается"
    return True
    


def total_power(player):
    """Сила всех надетых вещей. Сломанная вещь даёт 0."""
    power = 0
    count = []
    for item in player.slots.values():
        if item is not None:
            if item.durability > 0:
                if item not in count:
                    power += item.power
                    count.append(item)
            else:
                power += 0    
    return power
