from builds import publish
from world import Player, Item, BALANCE

def test_smth():
    p = Player("Вовчик", level = 5)
    p.equipment = [Item("Мечик", "меч")]
    build = publish(p, "Сет старорукого")
    assert build.stats["урон"] == 120
    BALANCE["меч"] = ("урон", 90)
    assert build.stats["урон"] == 120