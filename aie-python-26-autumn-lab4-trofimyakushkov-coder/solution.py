"""Книга приёмов. Патч 1.8.

Контракт приёма:  move(user, /, *targets, crit=False, **effects) -> (урон, статусы) | None
Движок зовёт:     cast(book, name, user, *targets, log=..., **effects)

Автопроверка импортирует этот модуль и ждёт в нём learn, cast, make_strike,
limited и book_for — см. README, раздел «Как сдавать».
"""
import inspect


def learn(book, move):
    """Положить приём в книгу, если его сигнатура совпадает с контрактом. Иначе TypeError."""
    sig = inspect.signature(move)
    expected = [inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.KEYWORD_ONLY, inspect.Parameter.VAR_KEYWORD]
    actual = []
    for param in sig.parameters.values():
        actual.append(param.kind)
    if actual != expected:
        raise TypeError
    book[move.__name__] = move

def cast(book, name, user, /, *targets, log, **effects):
    """Движок: найти приём по имени, разложить аргументы по его сигнатуре, записать в журнал."""
    move = book[name]
    sig = inspect.signature(move)
    bound = sig.bind(user, *targets, **effects)
    result = move(*bound.args, **bound.kwargs)
    if result is not None:
        log.append((user["name"], name, result[0]))
    return result

def make_strike(power, element):
    """Фабрика стихийных ударов: возвращает приём силы power со стихией element."""
    def move(user, /, *targets, crit=False, **effects):
        dmg = 0
        for t in targets:
            t['hp'] -= power
            dmg += power
        return dmg, {element: True}
    move.__name__ = element + str(power)
    return move


def limited(move, charges):
    """Обёртка с зарядами: считает их через nonlocal, при нуле возвращает None."""
    charges_left = charges
    def wrapper(user, /, *targets, crit=False, **effects):
        nonlocal charges_left
        if charges_left == 0:
            return None
        charges_left -= 1
        return move(user, *targets, crit=crit, **effects)
    wrapper.__name__ = move.__name__
    return wrapper


def book_for(character):
    """Книга: strike, nova, heal, status, critical_strike и огни fire10/20/40.

    Комплект зарядов nova — свой у каждого персонажа.
    """
    book = {}
    book["strike"] = strike
    book["nova"] = limited(nova, 3)
    book["heal"] = heal
    book["status"] = status
    book["critical_strike"] = critical_strike
    for power in (10, 20, 40):
        move = make_strike(power, "fire")
        book[move.__name__] = move
    return book

def strike(user, /, *targets, crit=False, **effects):
    if len(targets) != 1:
        raise TypeError
    if user["mana"] < 5:
        return None
    user["mana"] -= 5
    def hit(targets, dmg):
        for t in targets:
            t["hp"] -= dmg
        return dmg * len(targets)
    dmg = hit(targets, 10)
    return dmg, {}

def nova(user, /, *targets, crit=False, **effects):
    dmg = 0
    for t in targets:
        t["hp"] -= 30
        dmg += 30
    return dmg, {"burn": True}

def heal(user, /, *targets, crit=False, **effects):
    if user["hp"] != 100:
        user["hp"] = min(user["hp"] + 20, 100)
    return 0, {}

def status(user, /, *targets, crit=False, **effects):
    for t in targets:
        t["effects"].update(effects)
    return 0, effects

def critical_strike(user, /, *targets, crit=False, **effects):
    if len(targets) != 1:
        raise TypeError
    if user["mana"] < 5:
        return None
    user["mana"] -= 5
    def hit(targets, dmg):
        targets["hp"] -= dmg
        return dmg
    if crit:
        dmg = hit(targets[0], 20)
    else:
        dmg = hit(targets[0], 10)
    return dmg, {}