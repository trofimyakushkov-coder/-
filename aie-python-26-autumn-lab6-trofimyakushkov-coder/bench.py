"""Большой сервер: растёт ли работа операции вместе с числом игроков.

    python bench.py                 # ваш solution.py
    python bench.py --impl valera   # код Валеры

Одни и те же операции выполняются на сервере из world.json и на большом
сервере: те же игроки и задания плюс 30 000 игроков и 2 000 заданий.
Перед замером большой сервер заполняется через ваши же accept, report и
turn_in: у чужих игроков около 65 000 взятых и 5 000 сданных заданий,
из них 10 000 игроков на «Травах для лекаря» (2).

Время не измеряется. Считаются шаги интерпретатора, выполненные во время
операции. Встроенные функции на C шагов не дают, зато игроки и задания на
доске на время операций подменяются словарями, которые замечают обход
целиком. Число шагов не зависит от компьютера и одинаково при каждом запуске.

Условия прохождения — в README, задание 5.
"""
import argparse
import importlib
import json
import sys
import traceback
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH_FILE = __file__
TOOL = 3
FILLER_PLAYERS, FILLER_QUESTS = 30_000, 2_000
FIRST_PLAYER, FIRST_QUEST = 100_000, 1_000
EVENTS = ("wolf", "herb", "rat", "fair", "boss")
FILL_CAP = 2_000
GUARDED = ("players", "quests")
BIG = 1_000          # контейнер больше этого бывает только у всего сервера, а не у одного вызова
COPIERS = {list, tuple, set, frozenset, dict, sorted, sum, max, min, any, all, enumerate, reversed, zip,
           dict.copy, set.copy, list.copy, dict.fromkeys, deepcopy}


def small_world():
    return json.loads((HERE / "world.json").read_text(encoding="utf-8"))


class Tagged(int):
    """Номер чужого игрока или задания на большом сервере. Обычное число, только сравнения
    у него написаны на Python. Поэтому поиск перебором по большому списку (`in`, index,
    remove), сортировка и max по чужим записям дают шаги, хотя сами они работают на C.
    Поиск по ключу словаря или множества сравнений почти не делает и шагов не даёт."""

    __hash__ = int.__hash__

    def __eq__(self, other):
        return int.__eq__(self, other)

    def __ne__(self, other):
        return int.__ne__(self, other)

    def __lt__(self, other):
        return int.__lt__(self, other)

    def __le__(self, other):
        return int.__le__(self, other)

    def __gt__(self, other):
        return int.__gt__(self, other)

    def __ge__(self, other):
        return int.__ge__(self, other)


COUNTED = {getattr(Tagged, name).__code__ for name in ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__")}
FILLER_PIDS = [Tagged(FIRST_PLAYER + i) for i in range(FILLER_PLAYERS)]
FILLER_QIDS = [Tagged(FIRST_QUEST + j) for j in range(FILLER_QUESTS)]


def big_world():
    """Выданный мир плюс чужие игроки и чужие задания на те же события."""
    world = small_world()
    for i, pid in enumerate(FILLER_PIDS):
        world["players"].append({"id": pid, "nick": f"Filler {i:05}", "gold": 0})
    for j, qid in enumerate(FILLER_QIDS):
        world["quests"].append({"id": qid, "title": f"Поручение {j:04}",
                                "event": EVENTS[j % len(EVENTS)], "need": 1 + j % 4,
                                "reward": 10, "requires": []})
    return world


def filler_ops():
    """Чем заполнить большой сервер: взятые, засчитанные и сданные чужие задания."""
    for i, player in enumerate(FILLER_PIDS):
        j = i % FILLER_QUESTS
        first, second = FILLER_QIDS[j], FILLER_QIDS[(7 * i + 3) % FILLER_QUESTS]
        yield "accept", player, first
        if i % 6:
            yield "accept", player, second
        if i % 3 == 0:
            yield "report", player, EVENTS[j % len(EVENTS)], 1 + j % 4
        if i % 6 == 0:
            yield "turn_in", player, first
        if i % 3 == 1:
            yield "accept", player, 2          # «Травы» популярны: 10 000 чужих игроков на задании


QUEST_OPS = [
    ("accept", 3, 12), ("accept", 3, 2), ("accept", 3, 7), ("journal", 3),
    ("accept", 3, 4), ("accept", 3, 12), ("accept", 3, 99),
    ("report", 3, "wolf", 4), ("report", 3, "herb", 5), ("report", 3, "boss", 1),
    ("status", 3, 12), ("status", 3, 2), ("status", 3, 15), ("status", 3, 99),
    ("turn_in", 3, 2), ("turn_in", 3, 2), ("turn_in", 3, 12), ("turn_in", 3, 4), ("turn_in", 3, 99),
    ("abandon", 3, 7), ("abandon", 3, 7), ("abandon", 3, 99), ("accept", 3, 15),
    ("hunters", 12), ("hunters", 7), ("hunters", 99),
    ("accept", 1, 12), ("report", 1, "wolf", 6), ("status", 11, 2), ("accept", 11, 2), ("status", 11, 2),
    ("accept", 7, 12), ("report", 7, "wolf", 10), ("turn_in", 7, 12), ("accept", 7, 15),
    ("accept", 7, 9), ("report", 7, "wolf", 2), ("abandon", 7, 9), ("accept", 7, 9), ("journal", 7),
    ("apply_patch", {"rename": {12: "Волки у старой мельницы"}, "remove": []}),
    ("accept", 7, 12), ("journal", 3), ("status", 7, 12),
    ("accept", 11, 7), ("report", 11, "fair", 1), ("turn_in", 11, 7), ("accept", 1, 7), ("accept", 20, 7),
    ("hunters", 7),
    ("apply_patch", {"rename": {99: "Призрак"}, "remove": []}),
    ("apply_patch", {"rename": {}, "remove": [7, 99]}),
    ("apply_patch", {"rename": {4: "Крысы в погребе"}, "remove": [7]}),
    ("hunters", 7), ("status", 1, 7), ("status", 11, 7), ("journal", 1), ("accept", 1, 7),
    ("accept", 7, 2), ("report", 7, "herb", 7), ("turn_in", 7, 2), ("accept", 7, 15),
    ("report", 7, "boss", 1), ("turn_in", 7, 15), ("status", 7, 15),
    ("report", 20, "rat", 3), ("accept", 20, 4), ("report", 20, "rat", 3), ("journal", 20),
    ("apply_patch", {"rename": {}, "remove": []}),
    ("hunters", 4), ("hunters", 15), ("journal", 7),
]
OPS = QUEST_OPS


class FullScan(BaseException):
    """Операция обошла записи целиком. BaseException: except Exception её не скроет."""


class TooManySteps(BaseException):
    """Операция на большом сервере сделала слишком много шагов."""


WATCH = {"active": False, "op": None, "impl_file": None, "violation": None}


def _flag(message):
    """Запомнить нарушение: голый except в решении проглотит исключение, но не эту отметку."""
    if WATCH["violation"] is None:
        WATCH["violation"] = message
    return FullScan(message)


def _where():
    """Строка решения, из которой начался обход."""
    frames = [f for f in traceback.extract_stack() if Path(f.filename).resolve() != Path(__file__).resolve()]
    own = [f for f in frames if WATCH["impl_file"] and Path(f.filename).resolve() == WATCH["impl_file"]]
    frame = (own or frames or [None])[-1]
    if frame is None:
        return "место не найдено"
    return f"{Path(frame.filename).name}, строка {frame.lineno}: {(frame.line or '').strip()}"


class _Keys:
    """keys() записей. Бесплатно то, что и в CPython смотрит только на другой операнд: `in`, len,
    `другое & keys`, `keys >= другое`, `другое <= keys`, isdisjoint. Обход всех ключей замечается,
    в том числе `другое - keys`: в CPython он проходит по всему словарю."""

    def __init__(self, owner, view):
        self._owner, self._view = owner, view

    def _all(self, how):
        self._owner._seen(how)
        return self._view

    def __contains__(self, key):
        return key in self._view

    def __len__(self):
        return len(self._view)

    def __iter__(self):
        return iter(self._all("keys() в цикле"))

    def __reversed__(self):
        return reversed(self._all("reversed(keys())"))

    def __and__(self, other):
        return {key for key in other if key in self._view}

    __rand__ = __and__

    def __rsub__(self, other):
        return set(other) - self._all("… - keys()")

    def isdisjoint(self, other):
        return not any(key in self._view for key in other)

    def __ge__(self, other):
        return all(key in self._view for key in other)

    def __gt__(self, other):
        return len(self._view) > len(other) and self >= other

    def __sub__(self, other):
        return self._all("keys() - …") - other

    def __or__(self, other):
        return self._all("keys() | …") | other

    __ror__ = __or__

    def __xor__(self, other):
        return self._all("keys() ^ …") ^ other

    __rxor__ = __xor__

    def __le__(self, other):
        return self._all("keys() <= …") <= other

    def __lt__(self, other):
        return self._all("keys() < …") < other

    def __eq__(self, other):
        return self._all("keys() == …") == other

    __hash__ = None

    def __repr__(self):
        return repr(self._all("repr(keys())"))


class Guarded(dict):
    """Записи сервера, которые замечают обход целиком во время операции."""

    label = "?"

    def _seen(self, how):
        if WATCH["active"]:
            raise _flag(f'{WATCH["op"]}: полный перебор state["{self.label}"] через {how} — {_where()}')

    def __iter__(self):
        self._seen("for / list / sorted / set")
        return super().__iter__()

    def __reversed__(self):
        self._seen("reversed")
        return super().__reversed__()

    def keys(self):
        return _Keys(self, super().keys())

    def values(self):
        self._seen("values()")
        return super().values()

    def items(self):
        self._seen("items()")
        return super().items()

    def copy(self):
        self._seen("copy()")
        return super().copy()


def guard(state):
    for name in GUARDED:
        state[name] = Guarded(state[name])
        state[name].label = name
    return state


def _same_records(state, originals):
    for name in GUARDED:
        if state.get(name) is not originals[name]:
            return (f'state["{name}"] заменён другим словарём: меняйте записи на месте, '
                    f'а своё храните в state["progress"]')
    return None


def _show(name, args):
    return f"{name}({', '.join(repr(a) for a in args)})"


class _Counter:
    """Счётчик шагов sys.monitoring.

    События включаются один раз на весь прогон: включать и выключать их на каждый
    вызов дорого, когда загружено много кода (под pytest — в десятки раз). Шаги
    считаются, только пока идёт операция. Строки самого bench.py не считаются,
    кроме сравнений Tagged: их вызывает ваш код, когда ищет перебором.
    """

    def __init__(self):
        self.steps, self.cap = 0, None

    def __enter__(self):
        mon = sys.monitoring
        if mon.get_tool(TOOL) is not None:
            raise RuntimeError(f"инструмент sys.monitoring {TOOL} занят ({mon.get_tool(TOOL)}): "
                               f"выключите отладчик или coverage")
        mon.use_tool_id(TOOL, "lab6-bench")
        mon.register_callback(TOOL, mon.events.INSTRUCTION, self._tick)
        mon.register_callback(TOOL, mon.events.CALL, self._call)
        mon.set_events(TOOL, mon.events.INSTRUCTION | mon.events.CALL)
        return self

    def _call(self, code, offset, function, arg0):
        """Встроенная функция на C, которой отдали контейнер всего сервера: перебор без шагов."""
        if code.co_filename == BENCH_FILE:
            return sys.monitoring.DISABLE
        if not WATCH["active"]:
            return None
        try:
            big = function in COPIERS and len(arg0) > BIG
        except TypeError:
            return None
        if big:
            name = getattr(function, "__qualname__", repr(function))
            raise _flag(f'{WATCH["op"]}: {name}(...) получил контейнер на {len(arg0)} записей, '
                        f'это перебор всего сервера — {_where()}')
        return None

    def _tick(self, code, offset):
        if code.co_filename == BENCH_FILE and code not in COUNTED:
            return sys.monitoring.DISABLE
        if not WATCH["active"]:
            return None
        self.steps += 1
        if self.cap is not None and self.steps > self.cap:
            self.cap = None
            raise TooManySteps
        return None

    def call(self, function, args, shown, cap):
        """Вызвать операцию под счётчиком и охраной. Вернуть (шаги, ответ).

        Нарушение, которое решение поймало голым except, всё равно засчитывается после вызова."""
        self.steps, self.cap = 0, cap
        WATCH["op"], WATCH["active"], WATCH["violation"] = shown, True, None
        try:
            result = function(*args)
        except (TooManySteps, FullScan):
            raise
        except Exception as error:              # чужой код может упасть: идём дальше
            result = ("исключение", type(error).__name__)
        finally:
            WATCH["active"] = False
        if WATCH["violation"] is not None:
            raise FullScan(WATCH["violation"])
        if cap is not None and self.steps > cap:
            raise TooManySteps
        return self.steps, result

    def __exit__(self, *exc):
        WATCH["active"] = False
        mon = sys.monitoring
        mon.set_events(TOOL, 0)
        mon.register_callback(TOOL, mon.events.INSTRUCTION, None)
        mon.register_callback(TOOL, mon.events.CALL, None)
        mon.restart_events()
        mon.free_tool_id(TOOL)
        return False


def _long_list(value, path="", depth=4):
    """Список или кортеж длиннее BIG в state["progress"]: такой бывает только на весь сервер."""
    if isinstance(value, (list, tuple)) and len(value) > BIG:
        return path, len(value)
    if depth == 0:
        return None
    if isinstance(value, dict):
        items = dict.items(value)
    elif isinstance(value, (list, tuple)):
        items = enumerate(value)
    else:
        return None
    for key, inner in items:
        shown = f'["{key}"]' if isinstance(key, str) else f"[{key!r}]"
        found = _long_list(inner, path + shown, depth - 1)
        if found:
            return found
    return None


def run(impl, world, small=None):
    """Собрать сервер, (для большого) заполнить его и выполнить OPS.

    Вернуть шаги по операциям, ответы и первую ошибку (или None).
    small — шаги на маленьком сервере: на большом каждая операция получает предел 2·small + 20.
    """
    WATCH["impl_file"] = Path(impl.__file__).resolve() if getattr(impl, "__file__", None) else None
    stage = "большой сервер" if small is not None else "маленький сервер"
    try:
        state = guard(impl.new_state(world))
    except Exception as error:
        return [], [], f"{stage}: new_state упал: {type(error).__name__}: {error}"
    originals = {name: state[name] for name in GUARDED}
    steps, results = [], []
    try:
        with _Counter() as counter:
            if small is not None:
                for name, *args in filler_ops():
                    shown = _show(name, args)
                    try:
                        counter.call(getattr(impl, name), (state, *args), shown, FILL_CAP)
                    except TooManySteps:
                        return [], [], (f"{stage}, заполнение: {shown} сделал больше {FILL_CAP} шагов. "
                                        f"Работа операции растёт вместе с числом игроков и записей.")
                found = _long_list(state.get("progress"))
                if found:
                    path, size = found
                    size = f"{size:,}".replace(",", " ")
                    return [], [], (f'{stage}, заполнение: в state["progress"]{path} список на {size} записей. '
                                    f"Такой список растёт вместе с сервером, а `in` и `remove` по нему "
                                    f"перебирают его целиком: держите множество или словарь.")
            for number, (name, *args) in enumerate(OPS):
                shown = _show(name, args)
                cap = None if small is None else 2 * small[number] + 20
                try:
                    n, result = counter.call(getattr(impl, name), (state, *deepcopy(args)), shown, cap)
                except TooManySteps:
                    return steps, results, (f"{shown}: на большом сервере больше {cap} шагов, "
                                            f"на маленьком было {small[number]}. "
                                            f"Работа этой операции растёт вместе с сервером.")
                steps.append(n)
                results.append(result)
                problem = _same_records(state, originals)
                if problem:
                    return steps, results, f"{shown}: {problem}"
    except FullScan as scan:
        return steps, results, f"{stage}: {scan}"
    except RuntimeError as error:
        return steps, results, str(error)
    return steps, results, None


def verdict(impl):
    small_steps, small_results, problem = run(impl, small_world())
    if problem:
        return dict(passed=False, problem=problem, small=small_steps, big=[], results=small_results)
    big_steps, big_results, problem = run(impl, big_world(), small_steps)
    if problem is None:
        for number, (a, b) in enumerate(zip(small_results, big_results)):
            if a != b:
                problem = (f"{_show(OPS[number][0], OPS[number][1:])}: ответы на двух серверах разные: "
                           f"маленький — {a!r}, большой — {b!r}")
                break
    return dict(passed=problem is None, problem=problem, small=small_steps, big=big_steps,
                results=small_results,
                raised=sum(isinstance(r, tuple) and r[:1] == ("исключение",) for r in small_results))


def main():
    parser = argparse.ArgumentParser(description="Большой сервер: шаги вместо секунд")
    parser.add_argument("--impl", default="solution")
    module = importlib.import_module(parser.parse_args().impl)
    v = verdict(module)
    totals = {}
    for number, small in enumerate(v["small"]):
        name = OPS[number][0]
        big = v["big"][number] if number < len(v["big"]) else None
        row = totals.setdefault(name, [0, 0, 0, True])
        row[0] += 1
        row[1] += small
        if big is None:
            row[3] = False
        else:
            row[2] += big
    print(f"{'операция':12} {'вызовов':>8} {'шагов: маленький':>17} {'большой':>9}")
    for name, (calls, small, big, complete) in totals.items():
        print(f"{name:12} {calls:8} {small:17} {big if complete else '—':>9}")
    print(f"выполнено операций: {len(v['small'])} из {len(OPS)}, упало с исключением: {v.get('raised', 0)}")
    print("ПРОШЛО" if v["passed"] else "НЕ ПРОШЛО\n" + v["problem"])


if __name__ == "__main__":
    main()
