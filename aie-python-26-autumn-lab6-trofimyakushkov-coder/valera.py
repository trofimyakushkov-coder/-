"""Доска заданий от Валеры. С ним можно запускать те же тесты через --impl valera."""
from collections import defaultdict

LIMIT = 3


def ok():
    return {"status": "ok", "reason": None}


def denied(reason):
    return {"status": "denied", "reason": reason}


def _key(player, quest):
    # кортеж ключом? не уверен, что так можно
    # поэтому ключ сразу строкой: игрок и задание подряд
    return f"{player}{quest}"


def new_state(world):
    players = {p["id"]: {"nick": p["nick"], "gold": p["gold"]} for p in world["players"]}
    quests = {q["id"]: {"title": q["title"], "event": q["event"], "need": q["need"],
                        "reward": q["reward"], "requires": list(q["requires"])}
              for q in world["quests"]}
    progress = {
        # defaultdict, чтобы не ловить KeyError
        "count": defaultdict(int),
        # порядок в журнале не важен, а in по множеству быстрый
        "taken": {pid: set() for pid in players},
        # в журнале показываем названия, их и храню
        "done": {pid: set() for pid in players},
        "hunters": {qid: set() for qid in quests},
    }
    return {"players": players, "quests": quests, "progress": progress}


def accept(state, player, quest):
    quests, progress = state["quests"], state["progress"]
    if quest not in quests:
        return denied("unknown_quest")
    if _key(player, quest) in progress["count"]:
        return denied("already_active")
    done = progress["done"].get(player, set())
    if quests[quest]["title"] in done:
        return denied("already_done")
    required = {quests[q]["title"] for q in quests[quest]["requires"]}
    if required and not required & done:
        return denied("locked")
    if len(progress["taken"][player]) >= LIMIT:
        return denied("limit")
    progress["count"][_key(player, quest)] = 0
    progress["taken"][player].add(quest)
    progress["hunters"][quest].add(player)
    return ok()


def report(state, player, event, amount):
    count = state["progress"]["count"]
    # беру с доски задания на это событие и смотрю, взяты ли они
    for quest, info in state["quests"].items():
        key = _key(player, quest)
        if info["event"] == event and key in count:
            count[key] = min(info["need"], count[key] + amount)


def turn_in(state, player, quest):
    quests, progress = state["quests"], state["progress"]
    if quest not in quests:
        return denied("unknown_quest")
    done = progress["done"].setdefault(player, set())
    if quests[quest]["title"] in done:
        return denied("already_done")
    key = _key(player, quest)
    if key not in progress["count"]:
        return denied("not_active")
    if progress["count"][key] < quests[quest]["need"]:
        return denied("not_ready")
    del progress["count"][key]
    progress["taken"][player].discard(quest)
    done.add(quests[quest]["title"])
    state["players"][player]["gold"] += quests[quest]["reward"]
    return ok()


def abandon(state, player, quest):
    progress = state["progress"]
    if quest not in state["quests"]:
        return denied("unknown_quest")
    key = _key(player, quest)
    if not progress["count"].get(key):
        return denied("not_active")
    del progress["count"][key]
    progress["taken"][player].discard(quest)
    progress["hunters"][quest].discard(player)
    return ok()


def status(state, player, quest):
    quests, progress = state["quests"], state["progress"]
    title = quests[quest]["title"] if quest in quests else None
    if title in progress["done"].get(player, set()):
        return "done"
    return progress["count"][_key(player, quest)]


def journal(state, player):
    quests, count = state["quests"], state["progress"]["count"]
    return [(quest, quests[quest]["title"], count[_key(player, quest)], quests[quest]["need"])
            for quest in state["progress"]["taken"][player]]


def hunters(state, quest):
    if quest not in state["quests"]:
        return None
    return sorted(state["progress"]["hunters"][quest])


def apply_patch(state, patch):
    quests, progress = state["quests"], state["progress"]
    for quest in [*patch["rename"], *patch["remove"]]:
        if quest not in quests:
            return denied("unknown_quest")
    for quest, title in patch["rename"].items():
        quests[quest]["title"] = title
    for quest in patch["remove"]:
        for player in list(progress["hunters"][quest]):
            progress["count"].pop(_key(player, quest), None)
            progress["taken"][player].discard(quest)
            state["players"][player]["gold"] += quests[quest]["reward"] // 2
        del progress["hunters"][quest]
        del quests[quest]
    return ok()
