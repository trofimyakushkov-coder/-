from models import GameState

def rename_player(
    state: GameState,
    actor: str,
    player: str,
    name: str,
) -> bool:
    admin = state.players.get(actor)
    if admin is None or admin.role != "admin":
        return False
    target = state.players.get(player)
    if target is None:
        return False
    target.name = name
    return True

def rename_quest(
    state: GameState,
    actor: str,
    quest: str,
    name: str,
) -> bool:
    admin = state.players.get(actor)
    if admin is None or admin.role != "admin":
        return False
    quest_data = state.quests.get(quest)
    if quest_data is None:
        return False
    quest_data["name"] = name
    return True

def set_role(
    state: GameState,
    actor: str,
    player: str,
    role: str,
) -> bool:
    admin = state.players.get(actor)
    if admin is None or admin.role != "admin":
        return False
    target = state.players.get(player)
    if target is None or role not in ("player", "admin", "guest"):
        return False
    target.role = role
    return True