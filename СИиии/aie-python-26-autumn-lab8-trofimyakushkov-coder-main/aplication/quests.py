from domain.models import GameState

def accept(state: GameState, actor: str, quest: str) -> bool:
    player = state.players.get(actor)
    if player is None or quest not in state.quests:
        return False
    if quest in state.progress[actor]:
        return False
    state.progress[actor][quest] = {
        "steps": 0,
        "rewarded": False,
    }
    return True

def claim(state: GameState, actor: str, quest: str) -> bool:
    player = state.players.get(actor)
    if player is None or quest not in state.progress[actor]:
        return False
    progress = state.progress[actor][quest]
    quest_data = state.quests[quest]
    if progress["steps"] < quest_data["target"] or progress["rewarded"]:
        return False
    player.gold += quest_data["reward"]
    progress["rewarded"] = True
    return True