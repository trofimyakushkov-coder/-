"""Крафт. Здесь вы пишете новую систему.

Рецепты и вместимость инвентаря лежат в recipes.py: их держит остальной
сервер, не трогайте. Правила и контракт — в README.
"""
import random
from recipes import CAPACITY, RECIPES


def craft(inventory, recipe_name, player_level):
    if recipe_name not in RECIPES:
        raise ValueError("Такого рецепта нет")
    recipe = RECIPES[recipe_name]
    if type(player_level) is not int or player_level < 1:
        raise ValueError("Некорректный уровень игрока")
    if player_level < recipe["level"]:
        raise ValueError("Слишком маленький уровень для рецепта")
    if len(inventory) >= CAPACITY:
        raise ValueError("Инвентарень полон")
    ingredients = []
    for name, need in recipe["ingredients"].items():
        candidats = []
        count = 0
        for item in inventory:
            if item["name"] == name and not item.get("equipped", False):
                count += 1
                candidats.append(item)
        if count < need:
            raise ValueError("Не хватает ингридиентов")
        candidats.sort(key=lambda item: item["quality"], reverse=True)
        select = candidats[:need]
        ingredients.extend(select)
    quality = ingredients[0]["quality"]
    for item in ingredients:
        if item["quality"] < quality:
            quality = item["quality"]
    if random.random() < recipe["fail_chance"]:
        for item in ingredients:
            inventory.remove(item)
        return None
    result = {"name": recipe_name, "quality": quality}
    used = ingredients.copy()
    unused_items = []
    for item in inventory:
        for selected in used:
            if item is selected:
                used.remove(selected)
                break
        else:
            unused_items.append(item)
    inventory[:]= unused_items
    inventory.append(result)
    return result
