from adapter import create_game

def main() -> None:
    data = {
        "players": {
            "p1": {
                "name": "Лина",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            },
            "p2": {
                "name": "Марк",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            },
        },
        "recipes": {
            "sword": {"cost": 3, "power": 2},
        },
        "quests": {
            "q1": {
                "name": "Перевал",
                "target": 1,
                "reward": 7,
                "cost": 5,
            },
        },
        "abilities": {
            "dash": {"charges": 2, "bonus": 1},
        },
    }
    game = create_game(data)
    game.execute("p1", "craft", recipe="sword", item="blade")
    game.execute("p1", "equip", item="blade")
    game.execute("p1", "accept", quest="q1")
    game.execute("p2", "accept", quest="q1")
    game.execute(
        "p1",
        "party",
        party="party-1",
        members=["p1", "p2"],
        quest="q1",
    )
    game.execute("p1", "march", party="party-1")
    game.execute("p1", "claim", quest="q1")
    game.execute("p2", "claim", quest="q1")
    report = game.report("party-1")
    if report is not None:
        print(report.decode("utf-8"))

if __name__ == "__main__":
    main()