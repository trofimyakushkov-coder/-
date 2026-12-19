from aplication.adapter import create_game
from shlex import split

def show(game):
    state = game.view()
    print("\n--Персонаж--")
    for pid, p in state["players"].items():
        print(f'{pid}: {p["name"]} | энергия: {p["energy"]} | ' f'руда: {p["ore"]} | золото: {p["gold"]} | ' f'роль: {p["role"]}')
        print(f'Предметы: {p["inventory"]} | экипировка: {p["equipped"]}')
        print(f'Способность: {p["abilities"]}')
    print("\n--Задача--")
    for pid, q in state["quests"].items():
        print(pid, q)
    print("\n--Отряды--")
    for pid, p in state["parties"].items():
        print(pid, p)

def main():
    data = {
        "players":{
            "p1": {"name": "Лина", "energy": 30, "ore": 10, "gold": 0, "role": "player"},
            "p2": {"name": "Марк", "energy": 30, "ore": 10, "gold": 0, "role": "player"},
            "admin": {"name": "Админ", "energy": 30, "ore": 10, "gold": 0, "role": "admin"},
        },
        "recipes":{
            "sword": {"cost": 3, "power": 2},
            "axe": {"cost": 5, "power": 4},
        },
        "quests":{
            "q1": {"name": "Перевал", "target": 2, "reward": 7, "cost": 5},
            "q2": {"name": "Лес", "target": 3, "reward": 10, "cost": 7},
        },
        "abilities": {"dash": {"charges": 2, "bonus": 1}}
    }
    game = create_game(data)
    print("Вы в игре. Введите help для списка команд.")
    while True:
        parts = input("> ").split()
        if not parts:
            continue
        if parts[0] == "exit":
            break
        if parts[0] == "help":
            print("""
show
p1 craft sword my_sword
p1 equip my_sword
p1 learn dash
p1 accept q1
p1 party team1 q1 p1 p2
p1 march team1
p1 march team1 dash
p1 claim q1
p1 save_build build1
report team1
admin rename_player p1 Алекс
admin rename_quest q1 Гора
admin set_role p1 guest
exit
            """)
            continue
        if parts[0] == "show":
            show(game)
            continue
        if parts[0] == "report" and len(parts) == 2:
            report = game.report(parts[1])
            print(report.decode("utf-8") if report else "Отчёт недоступен")
            continue
        if len(parts) < 2:
            print("Некорректная команда")
            continue
        actor = parts[0]
        command = parts[1]
        p = parts[2:]
        try:
            if command == "craft" and len(p) == 2:
                params = {"recipe": p[0], "item": p[1]}
            elif command == "equip" and len(p) == 1:
                params = {"item": p[0]}
            elif command == "learn" and len(p) == 1:
                params = {"ability": p[0]}
            elif command == "accept" and len(p) == 1:
                params = {"quest": p[0]}
            elif command == "party" and len(p) >= 3:
                params = {
                    "party": p[0],
                    "quest": p[1],
                    "members": p[2:]
                }
            elif command == "march" and len(p) in (1, 2):
                params = {"party": p[0]}
                if len(p) == 2:
                    params["ability"] = p[1]
            elif command == "claim" and len(p) == 1:
                params = {"quest": p[0]}
            elif command == "save_build" and len(p) == 1:
                params = {"build": p[0]}
            elif command == "rename_player" and len(p) >= 2:
                params = {"player": p[0], "name": " ".join(p[1:])}
            elif command == "rename_quest" and len(p) >= 2:
                params = {"quest": p[0], "name": " ".join(p[1:])}
            elif command == "set_role" and len(p) == 2:
                params = {"player": p[0], "role": p[1]}
            else:
                print("Неизвестная команда или неверные аргументы")
                continue
            success = game.execute(actor, command, **params)
            print("Команда выполнена" if success else "Команда отклонена")
        except (ValueError, TypeError, KeyError) as e:
            print("Ошибка:", e)

if __name__ == "__main__":
    main()