import inspect
from collections.abc import Callable
from typing import Any
from models import GameState
from models import GameState, Party

class Game:
    def __init__(self, state: GameState) -> None:
        self.state = state
        self.commands: dict[str, Callable[..., bool]] = {}
        self.register_command("craft", self.craft)
        self.register_command("equip", self.equip)
        self.register_command("learn", self.learn)
        self.register_command("save_build", self.save_build)
        self.register_command("accept", self.accept)
        self.register_command("party", self.party)
        self.register_command("march", self.march)
        self.register_command("claim", self.claim)
        self.register_command("rename_player", self.rename_player)
        self.register_command("rename_quest", self.rename_quest)
        self.register_command("set_role", self.set_role)

    def register_command(self, name: str, handler: Callable[..., bool]) -> None:
        self.commands[name] = handler

    def execute(self, actor: str, command: str, **args: Any) -> bool:
        ok = False
        try:
            player = self.state.players.get(actor)
            handler = self.commands.get(command)
            if player is None or handler is None:
                return self._finish(actor, command, False)
            if player.role not in ("player", "admin"):
                return self._finish(actor, command, False)
            inspect.signature(handler).bind(actor, **args)
            ok = bool(handler(actor, **args))
        except (TypeError, KeyError, ValueError):
            ok = False
        return self._finish(actor, command, ok)

    def craft(self, actor: str, recipe: str, item: str) -> bool:
        player = self.state.players.get(actor)
        recipe_data = self.state.recipes.get(recipe)
        if player is None or recipe_data is None:
            return False
        if item in self.state.items:
            return False
        cost = recipe_data["cost"]
        if player.ore < cost:
            return False
        player.ore -= cost
        self.state.items[item] = {
            "owner": actor,
            "recipe": recipe,
            "power": recipe_data["power"],
        }
        player.inventory.append(item)
        return True

    def equip(self, actor: str, item: str) -> bool:
        player = self.state.players.get(actor)
        item_data = self.state.items.get(item)
        if player is None or item_data is None:
            return False
        if item_data["owner"] != actor:
            return False
        if item not in player.inventory:
            return False
        if player.equipped is not None:
            player.inventory.append(player.equipped)
        player.inventory.remove(item)
        player.equipped = item
        return True

    def learn(self, actor: str, ability: str) -> bool:
        player = self.state.players.get(actor)
        ability_data = self.state.abilities.get(ability)
        if player is None or ability_data is None:
            return False
        if ability in player.abilities:
            return False
        player.abilities[ability] = ability_data["charges"]
        return True

    def accept(self, actor: str, quest: str) -> bool:
        player = self.state.players.get(actor)
        if player is None or quest not in self.state.quests:
            return False
        if quest in self.state.progress[actor]:
            return False
        self.state.progress[actor][quest] = {
            "steps": 0,
            "rewarded": False,
        }
        return True

    def party(self, actor: str, party: str, members: list[str], quest: str) -> bool:
        if party in self.state.parties:
            return False
        if not members or len(members) != len(set(members)):
            return False
        if actor not in members:
            return False
        if quest not in self.state.quests:
            return False
        for member in members:
            if member not in self.state.players:
                return False
            if quest not in self.state.progress[member]:
                return False
            progress = self.state.progress[member][quest]
            if progress["steps"] >= self.state.quests[quest]["target"]:
                return False
        self.state.parties[party] = Party(party, members, quest)
        return True

    def march(self, actor: str, party: str, ability: str | None = None) -> bool:
        current_party = self.state.parties.get(party)
        if current_party is None or current_party.closed:
            return False
        if actor not in current_party.members:
            return False
        actor_player = self.state.players[actor]
        ability_bonus = 0
        if ability is not None:
            if ability not in actor_player.abilities:
                return False
            if actor_player.abilities[ability] <= 0:
                return False
            ability_bonus = self.state.abilities[ability]["bonus"]
        quest = self.state.quests[current_party.quest]
        target = quest["target"]
        cost = quest["cost"]
        players = [
            self.state.players[member]
            for member in current_party.members
        ]
        costs = []
        for player in players:
            power = 0
            if player.equipped is not None:
                power = self.state.items[player.equipped]["power"]
            energy_cost = max(1, cost - power - ability_bonus)
            if player.energy < energy_cost:
                return False
            costs.append(energy_cost)
        for player, energy_cost in zip(players, costs):
            player.energy -= energy_cost
        if ability is not None:
            actor_player.abilities[ability] -= 1
        current_party.steps += 1
        for member in current_party.members:
            progress = self.state.progress[member][current_party.quest]
            progress["steps"] = min(target, progress["steps"] + 1)
        if current_party.steps >= target:
            current_party.closed = True
            self.state.reports[party] = {
                "party": party,
                "steps": current_party.steps,
                "members": {
                    player.id: {
                        "name": player.name,
                        "energy": player.energy,
                    }
                    for player in players
                },
            }
        return True

    def claim(self, actor: str, quest: str) -> bool:
        player = self.state.players.get(actor)
        if player is None or quest not in self.state.progress[actor]:
            return False
        progress = self.state.progress[actor][quest]
        quest_data = self.state.quests[quest]
        if progress["steps"] < quest_data["target"] or progress["rewarded"]:
            return False
        player.gold += quest_data["reward"]
        progress["rewarded"] = True
        return True

    def rename_player(self, actor: str, player: str, name: str) -> bool:
        admin = self.state.players.get(actor)
        if admin is None or admin.role != "admin":
            return False
        target = self.state.players.get(player)
        if target is None:
            return False
        target.name = name
        return True

    def rename_quest(self, actor: str, quest: str, name: str) -> bool:
        admin = self.state.players.get(actor)
        if admin is None or admin.role != "admin":
            return False
        quest_data = self.state.quests.get(quest)
        if quest_data is None:
            return False
        quest_data["name"] = name
        return True

    def set_role(self, actor: str, player: str, role: str) -> bool:
        admin = self.state.players.get(actor)
        if admin is None or admin.role != "admin":
            return False
        target = self.state.players.get(player)
        if target is None or role not in ("player", "admin", "guest"):
            return False
        target.role = role
        return True

    def _finish(self, actor: str, command: str, ok: bool) -> bool:
        self.state.log.append({
            "actor": actor,
            "command": command,
            "ok": ok,
        })
        return ok

    def save_build(self, actor: str, build: str) -> bool:
        player = self.state.players.get(actor)
        if player is None:
            return False
        if build in self.state.builds:
            return False
        equipment = None
        if player.equipped is not None:
            equipment = self.state.items[player.equipped].copy()
        self.state.builds[build] = {
            "player": actor,
            "energy": player.energy,
            "equipment": equipment,
        }
        return True

    def report(self, party: str) -> bytes | None:
        saved_report = self.state.reports.get(party)
        if saved_report is None:
            return None
        lines = [
            f"Отряд: {saved_report['party']}",
            f"Этапов пройдено: {saved_report['steps']}",
        ]
        for player_id, member in saved_report["members"].items():
            lines.append(
                f"{member['name']}: энергия {member['energy']}"
            )
        return "\n".join(lines).encode("utf-8")