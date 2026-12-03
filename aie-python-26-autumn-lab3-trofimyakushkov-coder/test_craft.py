"""Ваши тесты крафта.

Реализацию берите только из фикстуры impl (она в conftest.py): тогда эти же
тесты можно прогнать на коде Валеры, а автопроверка — на своих реализациях.

    python3 -m pytest -q                        # ваш craft.py
    python3 -m pytest -q --impl valera_craft    # код Валеры

Все тесты и помощники держите в этом файле.
"""
from recipes import CAPACITY, RECIPES
import pytest, copy, subprocess, sys
from mimic import describe_functions

def item(name, quality=3, equipped=False):
    thing = {"name": name, "quality": quality}
    if equipped:
        thing["equipped"] = True
    return thing


def test_torch(impl):
    """Пример. У факела шанс провала 0.0, поэтому кубик можно не трогать."""
    inventory = [item("палка", 2), item("смола", 4), item("кожа")]
    torch = impl.craft(inventory, "факел", 1)
    assert torch == {"name": "факел", "quality": 2}
    assert inventory == [item("кожа"), torch]

def test_not_enough_ingredients(impl):
    inventory = [item("палка", 2)]
    before = inventory.copy()
    with pytest.raises(ValueError):
        impl.craft(inventory, "факел", 1)
    assert inventory == before

def test_enough_items_inventory(impl):
    inventory = [item("палка", 2), item("смола", 2)]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 2}
    assert inventory == [result]

def test_full_inventory(impl):
    inventory = [item("алах")] * CAPACITY
    assert len(inventory) == CAPACITY
    with pytest.raises(ValueError):
        impl.craft(inventory, "факел", 1)
    assert len(inventory) == CAPACITY

def test_failed_craft_inventory(impl, monkeypatch):
    inventory = [item("сталь", 3), item("сталь", 5), item("дерево", 2)]
    before = copy.deepcopy(inventory)
    before_items = inventory.copy()
    patch_random(monkeypatch, impl, 0.0)
    result = impl.craft(inventory, "меч", 5)
    assert result is None
    assert inventory == before
    assert all(
        current is original
        for current, original in zip(inventory, before_items)
    )

def test_failed_craft_below_boundary(impl, monkeypatch):
    inventory = [item("доска", 1), item("доска", 2), item("доска", 3), item("кожа", 2), item("меч", 1)]
    before = copy.deepcopy(inventory)
    patch_random(monkeypatch, impl, 0.149)
    result = impl.craft(inventory, "щит", 3)
    assert result is None
    assert inventory == before

def test_missing_last_ingredient(impl):
    inventory = [item("трава", 3), item("трава", 4)]
    before = copy.deepcopy(inventory)
    before_ids = [id(thing) for thing in inventory]
    with pytest.raises(ValueError):
        impl.craft(inventory, "зелье лечения", 2)
    assert inventory == before
    assert [id(thing) for thing in inventory] == before_ids

def test_best_quality(impl, monkeypatch):
    stick = item("палка", 2)
    inventory = [stick, item("палка", 5), item("смола", 4)]
    patch_random(monkeypatch, impl, 0.9)
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 4}
    assert inventory == [stick, result]
    assert inventory[0] is stick

def test_unknown_recipe(impl):
    inventory = [item("палка"), item("смола")]
    with pytest.raises(ValueError):
        impl.craft(inventory, "неизвестный рецепт", 1)


def test_full_inventory_with_ingredients(impl):
    inventory = [item("палка"), item("смола")]
    for i in range(CAPACITY - 2):
        inventory.append(item("камень"))
    with pytest.raises(ValueError):
        impl.craft(inventory, "факел", 1)


def test_two_sticks(impl):
    inventory = [item("палка", 2), item("палка", 5), item("смола", 3)]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 3}
    assert len(inventory) == 2

def test_equipped_stick(impl):
    inventory = [item("палка", 5, equipped=True), item("палка", 2), item("смола", 3)]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 2}

def test_equip_ingredients(impl):
    equipped_item = {**item("палка", 2), "equipped": True}
    inventory = [equipped_item, item("палка", 2), item("смола", 3)]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 2}
    assert inventory == [equipped_item, result]

def test_invalid_player_level(impl):
    inventory = [item("палка", 2), item("смола", 3)]
    before = inventory.copy()
    with pytest.raises(ValueError):
        impl.craft(inventory, "факел", True)
    assert inventory == before

def patch_random(monkeypatch, impl, value):
    if callable(impl.random):
        monkeypatch.setattr(impl, "random", lambda: value)
    else:
        monkeypatch.setattr(impl.random, "random", lambda: value)

def test_failed_craft_boundary(impl, monkeypatch):
    inventory = [item("доска", 1), item("доска", 2), item("доска", 3), item("кожа", 2), item("меч", 1)]
    patch_random(monkeypatch, impl, RECIPES["щит"]["fail_chance"])
    result = impl.craft(inventory, "щит", 3)
    assert result is not None
    assert result["name"] == "щит"

def test_valera_closure(impl):
    steel = item("сталь", 2)
    wood = item("дерево", 3)
    inventory = [steel, wood]
    before = copy.deepcopy(inventory)
    before_ids = [id(thing) for thing in inventory]
    with pytest.raises(ValueError):
        impl.craft(inventory, "меч", 5)
    assert inventory == before
    assert [id(thing) for thing in inventory] == before_ids

def test_level_check_under_optimization(impl):
    with open(impl.__file__, encoding="utf-8") as file:
        source = file.read()
    code = compile(source, impl.__file__, "exec", optimize=1)
    namespace = {"__name__": "optimized_craft_test"}
    exec(code, namespace)
    craft = namespace["craft"]
    inventory = [item("звёздная пыль"), item("звёздная пыль"), item("звёздная пыль"), item("дерево")]
    with pytest.raises(ValueError):
        craft(inventory, "посох архимага", 1)
    with pytest.raises(ValueError):
        craft([item("палка"), item("смола")], "факел", True)

def test_level_100_recipe(impl):
    inventory = [item("звёздная пыль"), item("звёздная пыль"), item("звёздная пыль"), item("дерево")]
    with pytest.raises(ValueError):
        impl.craft(inventory, "посох архимага", 99)


def test_level_100_can_craft(impl, monkeypatch):
    inventory = [item("звёздная пыль", 3), item("звёздная пыль", 3), item("звёздная пыль", 3), item("дерево", 3)]
    patch_random(monkeypatch, impl, 0.9)
    result = impl.craft(inventory, "посох архимага", 100)
    assert result == {"name": "посох архимага", "quality": 3}


def test_two_same_ingredients(impl, monkeypatch):
    inventory = [item("трава", 2), item("трава", 4), item("флакон", 3)]
    patch_random(monkeypatch, impl, 0.9)
    result = impl.craft(inventory, "зелье лечения", 2)
    assert result == {"name": "зелье лечения", "quality": 2}
    assert inventory == [result]

def test_extra_items_remain(impl):
    inventory = [item("палка", 2), item("смола", 3), item("камень", 4)]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 2}
    assert inventory == [item("камень", 4), result]

def test_invalid_level_and_full_inventory(impl):
    inventory = [item("камень") for i in range(CAPACITY)]
    with pytest.raises(ValueError):
        impl.craft(inventory, "факел", 0)

def test_low_level_and_full_inventory(impl):
    inventory = [item("камень") for i in range(CAPACITY)]
    with pytest.raises(ValueError):
        impl.craft(inventory, "меч", 1)

def test_two_identical_ingredient_objects(impl):
    first_stick = item("палка", 2)
    second_stick = item("палка", 5)
    resin = item("смола", 3)
    inventory = [first_stick, second_stick, resin]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 3}
    assert inventory == [first_stick, result]

def test_removes_exactly_selected_ingredients(impl):
    first_stick = item("палка", 2)
    second_stick = item("палка", 5)
    third_stick = item("палка", 1)
    resin = item("смола", 4)
    inventory = [first_stick, second_stick, third_stick, resin]
    result = impl.craft(inventory, "факел", 1)
    assert result == {"name": "факел", "quality": 4}
    assert inventory == [first_stick, third_stick, result]

def test_unknown_recipe_and_invalid_level(impl):
    with pytest.raises(ValueError):
        impl.craft([], "неизвестный рецепт", 0)

def test_random_patch_works(impl, monkeypatch):
    inventory = [item("сталь", 3), item("сталь", 4), item("дерево", 5)]
    patch_random(monkeypatch, impl, 0.0)
    result = impl.craft(inventory, "меч", 5)
    assert result is None
    assert inventory == [item("сталь", 3), item("сталь", 4), item("дерево", 5)]

#тест на то что предмет уничтожен если крафт не получился из-за неудачи   
def test_failed_craft_removes_ingredients(impl, monkeypatch):
    inventory = [item("доска", 1), item("доска", 2), item("доска", 3), item("кожа", 2), item("меч", 1)]
    before = copy.deepcopy(inventory)
    patch_random(monkeypatch, impl, 0.0)
    result = impl.craft(inventory, "щит", 3)
    assert result is None
    assert inventory != before
    assert len(inventory) < len(before)

def test_describe_functions():
    source = "def hello(a, b=None):\n    pass"
    result = describe_functions(source)
    assert result[0]["name"] == "hello"
    assert result[0]["arguments"] == 2
    assert result[0]["line"] == 1
    assert result[0]["has_default_none"] == True