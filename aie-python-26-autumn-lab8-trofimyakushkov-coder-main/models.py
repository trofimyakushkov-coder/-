from copy import deepcopy
from typing import Any

class Player:
    def __init__(self, player_id: str, data: dict[str, Any]) -> None:
        self.id = player_id
        self.name = data["name"]
        self.energy = data["energy"]
        self.ore = data["ore"]
        self.gold = data["gold"]
        self.role = data["role"]
        self.inventory = []
        self.equipped = None
        self.abilities = {}

    def spend_energy(self, amount: int) -> bool:
        if self.energy < amount:
            return False
        self.energy -= amount
        return True

class Party:
    def __init__(self, party_id: str, members: list[str], quest: str) -> None:
        self.id = party_id
        self.members = list(members)
        self.quest = quest
        self.steps = 0
        self.closed = False

class GameState:
    def __init__(self, data: dict[str, Any]) -> None:
        self.players = {
            player_id: Player(player_id, player_data)
            for player_id, player_data in data["players"].items()
        }
        self.recipes = {
            recipe_id: dict(recipe_data)
            for recipe_id, recipe_data in data["recipes"].items()
        }
        self.quests = {
            quest_id: dict(quest_data)
            for quest_id, quest_data in data["quests"].items()
        }
        self.abilities = {
            ability_id: dict(ability_data)
            for ability_id, ability_data in data["abilities"].items()
        }
        self.items = {}
        self.progress = {
            player_id: {}
            for player_id in self.players
        }
        self.builds = {}
        self.parties = {}
        self.reports = {}
        self.log = []
        self.next_item_id = 1
        self.next_party_id = 1
        self.next_build_id = 1

    def view(self) -> dict[str, Any]:
        return {
            "players": {
                player_id: {
                    "name": player.name,
                    "energy": player.energy,
                    "ore": player.ore,
                    "gold": player.gold,
                    "role": player.role,
                    "inventory": list(player.inventory),
                    "equipped": player.equipped,
                    "abilities": dict(player.abilities),
                }
                for player_id, player in self.players.items()
            },
            "items": deepcopy(self.items),
            "quests": deepcopy(self.quests),
            "progress": deepcopy(self.progress),
            "builds": deepcopy(self.builds),
            "parties": {
                party_id: {
                    "members": list(party.members),
                    "quest": party.quest,
                    "steps": party.steps,
                    "closed": party.closed,
                }
                for party_id, party in self.parties.items()
            },
            "reports": deepcopy(self.reports),
            "log": deepcopy(self.log),
        }