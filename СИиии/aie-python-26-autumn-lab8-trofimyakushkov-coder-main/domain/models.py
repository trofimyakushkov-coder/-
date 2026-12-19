from copy import deepcopy
from typing import Any

class Player:
    id: str
    name: str
    energy: int
    ore: int
    gold: int
    role: str
    inventory: list[str]
    equipped: str | None
    abilities: dict[str, int]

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

class Party:
    id: str
    members: list[str]
    quest: str
    steps: int
    closed: bool

    def __init__(
        self, party_id: str, members: list[str], quest: str) -> None:
        self.id = party_id
        self.members = list(members)
        self.quest = quest
        self.steps = 0
        self.closed = False

class GameState:
    players: dict[str, Player]
    recipes: dict[str, dict[str, int]]
    quests: dict[str, dict[str, Any]]
    abilities: dict[str, dict[str, int]]
    items: dict[str, dict[str, Any]]
    progress: dict[str, dict[str, dict[str, int | bool]]]
    builds: dict[str, dict[str, Any]]
    parties: dict[str, Party]
    reports: dict[str, dict[str, Any]]
    log: list[dict[str, Any]]

    def __init__(self, data: dict[str, Any]) -> None:
        self.players = {
            player_id: Player(player_id, player_data)
            for player_id, player_data in data["players"].items()
        }
        self.recipes = {
            key: dict(value) for key, value in data["recipes"].items()
        }
        self.quests = {
            key: dict(value) for key, value in data["quests"].items()
        }
        self.abilities = {
            key: dict(value) for key, value in data["abilities"].items()
        }
        self.items = {}
        self.progress = {player_id: {} for player_id in self.players}
        self.builds = {}
        self.parties = {}
        self.reports = {}
        self.log = []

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