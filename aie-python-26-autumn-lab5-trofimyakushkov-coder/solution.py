"""Решение лабы 5. Интерфейсы и формат данных описаны в API.md."""
from chat_parser import ParseError, parse_command
from functools import wraps
from inspect import signature

RANK = {None: 0, "member": 1, "officer": 2, "master": 3}

def requires_role(min_role):
    """Создать декоратор, проверяющий текущую роль отправителя."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            bound = signature(func).bind(*args, **kwargs)
            sender = bound.arguments["sender"]
            state = bound.arguments["state"]
            role = state["players"][sender]["role"]
            if RANK[role] < RANK[min_role]:
                return {"status": "denied", "reason": "forbidden"}
            return func(*args, **kwargs)
        return wrapper
    return decorator

def audit(function):
    """Добавить одну запись о вызове в переданный журнал."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        bound = signature(function).bind(*args, **kwargs)
        sender = bound.arguments["sender"]
        raw = bound.arguments["raw"]
        log = bound.arguments["log"]
        try:
            result = function(*args, **kwargs)
        except Exception as exc:
            log.append({"sender": sender, "raw": raw, "status": "error", "reason": None, "error": type(exc).__name__})
            raise
        log.append({"sender": sender, "raw": raw, "status": result["status"], "reason": result["reason"], "error": None})
        return result
    return wrapper

def whisper(state, sender, target, text):
    """Отправить личное сообщение игроку с ником target."""
    for player in state["players"].values():
        if player["nick"] == target:
            player["messages"].append({"sender": sender, "text": text})
            return {"status": "ok", "reason": None}
    return {"status": "denied", "reason": "player_not_found"}

@requires_role("officer")
def kick(state, sender, target):
    """Исключить игрока с ником target из гильдии отправителя."""
    for target_id, player in state["players"].items():
        if player["nick"] == target:
            break
    else:
        return {"status": "denied", "reason": "player_not_found"}
    sender_player = state["players"][sender]
    if player["guild"] is None or player["guild"] != sender_player["guild"]:
        return {"status": "denied", "reason": "forbidden"}
    if RANK[player["role"]] >= RANK[sender_player["role"]]:
        return {"status": "denied", "reason": "forbidden"}
    if sender_player["role"] == "officer":
        if player["role"] != "member":
            return {"status": "denied", "reason": "forbidden"}
    state["guilds"][player["guild"]]["members"].remove(target_id)    
    player["guild"] = None
    player["role"] = None    
   
    return {"status": "ok", "reason": None}

@requires_role("master")
def disband(state, sender):
    """Распустить гильдию отправителя."""
    guild_id = state["players"][sender]["guild"]
    members = state["guilds"][guild_id]["members"]
    for member_id in members:
        member = state["players"][member_id]
        member["guild"] = None
        member["role"] = None
    del state["guilds"][guild_id]
    return {"status": "ok", "reason": None}

def build_registry():
    """Вернуть новый словарь с тремя обработчиками и проверкой прав."""
    registry = {"w": whisper, "guild kick": kick, "guild disband": disband}
    return registry

@audit
def dispatch(state, sender, raw, *, registry, log):
    """Разобрать команду, проверить вызов и выполнить обработчик с журналом."""
    try:
        name, args = parse_command(raw)
    except ParseError:
        return {"status": "denied", "reason": "parse_error"}
    if name not in registry:
        return {"status": "denied", "reason": "unknown_command"}
    func = registry[name]
    try:
        signature(func).bind(state, sender, *args)
    except TypeError:
        return {"status": "denied", "reason": "bad_arguments"}
    return func(state, sender, *args)