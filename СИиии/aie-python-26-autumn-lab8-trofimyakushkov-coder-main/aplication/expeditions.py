from domain.models import GameState, Party


def create_party(
    state: GameState,
    actor: str,
    party: str,
    members: list[str],
    quest: str,
) -> bool:
    if party in state.parties:
        return False

    if not members or len(members) != len(set(members)):
        return False

    if actor not in members or quest not in state.quests:
        return False

    for member in members:
        if member not in state.players:
            return False
        if quest not in state.progress[member]:
            return False
        progress = state.progress[member][quest]
        if progress["steps"] >= state.quests[quest]["target"]:
            return False
    state.parties[party] = Party(party, members, quest)
    return True

def march(
    state: GameState,
    actor: str,
    party: str,
    ability: str | None = None,
) -> bool:
    current_party = state.parties.get(party)
    if current_party is None or current_party.closed:
        return False
    if actor not in current_party.members:
        return False
    actor_player = state.players[actor]
    ability_bonus = 0
    if ability is not None:
        if ability not in actor_player.abilities:
            return False
        if actor_player.abilities[ability] <= 0:
            return False
        ability_bonus = state.abilities[ability]["bonus"]
    quest = state.quests[current_party.quest]
    target = quest["target"]
    cost = quest["cost"]
    players = [
        state.players[member]
        for member in current_party.members
    ]
    costs: list[int] = []
    for player in players:
        power = 0
        if player.equipped is not None:
            power = state.items[player.equipped]["power"]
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
        progress = state.progress[member][current_party.quest]
        progress["steps"] = min(target, progress["steps"] + 1)
    if current_party.steps >= target:
        current_party.closed = True
        state.reports[party] = {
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