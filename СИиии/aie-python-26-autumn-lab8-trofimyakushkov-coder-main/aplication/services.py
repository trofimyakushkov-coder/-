from typing import Any
from domain.models import GameState

def craft(state: GameState, actor: str, recipe: str, item: str) -> bool:
    player = state.players.get(actor)
    recipe_data = state.recipes.get(recipe)
    if player is None or recipe_data is None or item in state.items:
        return False
    cost = recipe_data["cost"]
    if player.ore < cost:
        return False
    player.ore -= cost
    state.items[item] = {
        "owner": actor,
        "recipe": recipe,
        "power": recipe_data["power"],
    }
    player.inventory.append(item)
    return True

def equip(state: GameState, actor: str, item: str) -> bool:
    player = state.players.get(actor)
    item_data = state.items.get(item)
    if player is None or item_data is None:
        return False
    if item_data["owner"] != actor or item not in player.inventory:
        return False
    if player.equipped is not None:
        player.inventory.append(player.equipped)
    player.inventory.remove(item)
    player.equipped = item
    return True

def learn(state: GameState, actor: str, ability: str) -> bool:
    player = state.players.get(actor)
    ability_data = state.abilities.get(ability)
    if player is None or ability_data is None:
        return False
    if ability in player.abilities:
        return False
    player.abilities[ability] = ability_data["charges"]
    return True

def save_build(state: GameState, actor: str, build: str) -> bool:
    player = state.players.get(actor)
    if player is None or build in state.builds:
        return False
    equipment: dict[str, Any] | None = None
    if player.equipped is not None:
        equipment = state.items[player.equipped].copy()
    state.builds[build] = {
        "player": actor,
        "energy": player.energy,
        "equipment": equipment,
    }
    return True