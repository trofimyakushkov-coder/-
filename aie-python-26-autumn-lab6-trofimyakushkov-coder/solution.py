"""Решение лабы 6. Правила, данные и сигнатуры — в README.md."""
from typing import Any, cast

def ok() -> dict[str, str | None]:
    return {"status": "ok", "reason": None}

def denied(reason: str) -> dict[str, str | None]:
    return {"status": "denied", "reason": reason}

def new_state(world: dict[str, Any]) -> dict[str, Any]:
    """Собрать состояние сервера из записей world.json."""
    players = {p["id"]: {"nick": p["nick"], "gold": p["gold"]} 
               for p in world["players"]}
    quests = {q["id"]: {"title": q["title"],
                        "event": q["event"],
                        "need": q["need"],
                        "reward": q["reward"],
                        "requires": list(q["requires"])}
                for q in world["quests"]}
    progress = {
        "active": {pid: {} for pid in players},
        "journal": {pid: [] for pid in players},
        "done": {pid: set() for pid in players},
        "hunters": {qid: set() for qid in quests},
    }
    return {"players": players, "quests": quests, "progress": progress}

def accept(state: dict[str, Any], player: int, quest: int) -> dict[str, str | None]:
    """Игрок player берёт задание quest."""
    quests, progress = state["quests"], state["progress"]
    if quest not in quests:
        return denied("unknown_quest")
    if quest in progress["active"][player]:
        return denied("already_active")
    if quest in progress["done"][player]:
        return denied("already_done")
    for required in quests[quest]["requires"]:
        if required not in progress["done"][player]:
            return denied("locked")
    if len(progress["journal"][player]) >= 3:
        return denied("limit")
    progress["active"][player][quest] = 0
    progress["journal"][player].append(quest)
    progress["hunters"][quest].add(player)
    return ok()

def report(state: dict[str, Any], player: int, event: str, amount: int) -> None:
    """Засчитать игроку amount событий event. Ничего не возвращает."""
    quests = state["quests"]
    active = state["progress"]["active"][player]
    for quest in active:
        info = quests[quest]
        if info["event"] == event:
            active[quest] = min(info["need"], active[quest] + amount)

def turn_in(state: dict[str, Any], player: int, quest: int) -> dict[str, str | None]:
    """Игрок сдаёт готовое задание и получает награду."""
    quests, progress = state["quests"], state["progress"]
    if quest not in quests:
        return denied("unknown_quest")
    if quest in progress["done"][player]:
        return denied("already_done")
    if quest not in progress["active"][player]:
        return denied("not_active")
    if progress["active"][player][quest] < quests[quest]["need"]:
        return denied("not_ready")
    del progress["active"][player][quest]
    progress["journal"][player].remove(quest)
    progress["hunters"][quest].remove(player)
    progress["done"][player].add(quest)
    state["players"][player]["gold"] += quests[quest]["reward"]
    return ok()

def abandon(state: dict[str, Any], player: int, quest: int) -> dict[str, str | None]:
    """Игрок отказывается от взятого задания."""
    quests, progress = state["quests"], state["progress"]
    if quest not in quests:
        return denied("unknown_quest")
    if quest not in progress["active"][player]:
        return denied("not_active")
    del progress["active"][player][quest]
    progress["journal"][player].remove(quest)
    progress["hunters"][quest].remove(player)
    return ok()

def status(state: dict[str, Any], player: int, quest: int) -> int | str | None:
    """None — не взято, число — взято и столько засчитано, "done" — сдано."""
    progress = state["progress"]
    if quest in progress["done"][player]:
        return "done"
    if quest in progress["active"][player]:
        return cast(int, progress["active"][player][quest])
    return None

def journal(state: dict[str, Any], player: int) -> list[tuple[int, str, int, int]]:
    """Взятые задания игрока в порядке взятия: (номер, название, засчитано, нужно)."""
    quests, progress = state["quests"], state["progress"]
    result = []
    for quest in progress["journal"][player]:
        info = quests[quest]
        result.append((quest, info["title"], progress["active"][player][quest], info["need"]))
    return result

def hunters(state: dict[str, Any], quest: int) -> list[int] | None:
    """Отсортированные номера игроков, у которых задание взято, или None."""
    if quest not in state["quests"]:
        return None
    result = []
    for player in state["progress"]["hunters"][quest]:
        result.append(player)
    result.sort()
    return result

def apply_patch(state: dict[str, Any], patch: dict[str, Any]) -> dict[str, str | None]:
    """Патч Гоши: {"rename": {задание: название}, "remove": [задания]}."""
    quests, progress = state["quests"], state["progress"]
    rename = patch["rename"]
    remove = patch["remove"]
    for quest in rename:
        if quest not in quests:
            return denied("unknown_quest")
    for quest in remove:
        if quest not in quests:
            return denied("unknown_quest")
    for quest, title in rename.items():
        quests[quest]["title"] = title
    for quest in remove:
        reward = quests[quest]["reward"]
        hunters = progress["hunters"][quest]
        for player in hunters:
            del progress["active"][player][quest]
            progress["journal"][player].remove(quest)
            state["players"][player]["gold"] += reward // 2
        del progress["hunters"][quest]
        del quests[quest]
    return ok()