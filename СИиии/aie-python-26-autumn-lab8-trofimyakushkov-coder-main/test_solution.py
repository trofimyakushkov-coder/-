from typing import Any

def make_game(
    impl: Any,
    players: dict[str, dict[str, Any]] | None = None,
    recipes: dict[str, dict[str, Any]] | None = None,
    quests: dict[str, dict[str, Any]] | None = None,
    abilities: dict[str, dict[str, Any]] | None = None,
) -> Any:
    data = {
        "players": players or {
            "p": {
                "name": "Лина",
                "energy": 10,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": recipes or {},
        "quests": quests or {},
        "abilities": abilities or {},
    }
    return impl.create_game(data)

def test_craft(impl: Any) -> None:
    game = make_game(
        impl,
        recipes={"sword": {"cost": 3, "power": 2}},
    )
    assert game.execute("p", "craft", recipe="sword", item="s1")
    state = game.view()
    assert state["players"]["p"]["ore"] == 7
    assert state["players"]["p"]["inventory"] == ["s1"]
    assert state["items"]["s1"]["power"] == 2
    assert not game.execute("p", "craft", recipe="sword", item="s1")
    assert not game.execute("p", "craft", recipe="missing", item="s2")
    assert game.view()["players"]["p"]["ore"] == 7

def test_craft_without_resources(impl: Any) -> None:
    game = make_game(
        impl,
        players={
            "p": {
                "name": "Лина", "energy": 10, "ore": 2,
                "gold": 0, "role": "player",
            }
        },
        recipes={"sword": {"cost": 3, "power": 2}},
    )
    assert not game.execute("p", "craft", recipe="sword", item="s1")
    state = game.view()
    assert state["players"]["p"]["ore"] == 2
    assert state["players"]["p"]["inventory"] == []
    assert "s1" not in state["items"]

def test_equip_and_replace(impl: Any) -> None:
    game = make_game(
        impl,
        recipes={
            "sword": {"cost": 1, "power": 2},
            "axe": {"cost": 1, "power": 3},
        },
    )
    game.execute("p", "craft", recipe="sword", item="s1")
    game.execute("p", "craft", recipe="axe", item="a1")
    assert game.execute("p", "equip", item="s1")
    assert game.execute("p", "equip", item="a1")
    player = game.view()["players"]["p"]
    assert player["equipped"] == "a1"
    assert player["inventory"] == ["s1"]

def test_learn_ability(impl: Any) -> None:
    game = make_game(impl, abilities={"fireball": {"charges": 3}})
    assert game.execute("p", "learn", ability="fireball")
    assert game.view()["players"]["p"]["abilities"] == {"fireball": 3}
    assert not game.execute("p", "learn", ability="fireball")

def test_save_build_snapshot(impl: Any) -> None:
    game = make_game(
        impl,
        recipes={
            "r1": {"cost": 1, "power": 2},
            "r2": {"cost": 1, "power": 5},
        },
    )
    game.execute("p", "craft", recipe="r1", item="i1")
    game.execute("p", "craft", recipe="r2", item="i2")
    game.execute("p", "equip", item="i1")
    assert game.execute("p", "save_build", build="b1")
    game.execute("p", "equip", item="i2")
    assert game.view()["builds"]["b1"]["equipment"]["power"] == 2

def test_accept_quest(impl: Any) -> None:
    game = make_game(
        impl,
        quests={"q": {"name": "Поход", "target": 2, "cost": 2, "reward": 10}},
    )
    assert game.execute("p", "accept", quest="q")
    assert game.view()["progress"]["p"]["q"] == {
        "steps": 0, "rewarded": False
    }
    assert not game.execute("p", "accept", quest="q")

def test_create_party(impl: Any) -> None:
    players = {
        key: {
            "name": key, "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        }
        for key in ("p1", "p2")
    }
    game = make_game(
        impl,
        players=players,
        quests={"q": {"target": 2, "cost": 2, "reward": 10}},
    )
    game.execute("p1", "accept", quest="q")
    game.execute("p2", "accept", quest="q")
    assert game.execute(
        "p1", "party", party="party1", members=["p1", "p2"], quest="q"
    )
    assert game.view()["parties"]["party1"]["members"] == ["p1", "p2"]

def test_march(impl: Any) -> None:
    players = {
        key: {
            "name": key, "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        }
        for key in ("p1", "p2")
    }
    game = make_game(
        impl,
        players=players,
        quests={"q": {"target": 3, "cost": 4, "reward": 10}},
    )
    for player in players:
        game.execute(player, "accept", quest="q")
    game.execute(
        "p1", "party", party="party1", members=["p1", "p2"], quest="q"
    )
    assert game.execute("p1", "march", party="party1")
    state = game.view()
    assert state["players"]["p1"]["energy"] == 6
    assert state["players"]["p2"]["energy"] == 6
    assert state["parties"]["party1"]["steps"] == 1
    assert state["progress"]["p1"]["q"]["steps"] == 1
    assert state["progress"]["p2"]["q"]["steps"] == 1

def test_claim_reward_once(impl: Any) -> None:
    game = make_game(
        impl,
        quests={"q": {"target": 1, "cost": 2, "reward": 50}},
    )
    game.execute("p", "accept", quest="q")
    game.execute("p", "party", party="party1", members=["p"], quest="q")
    game.execute("p", "march", party="party1")
    assert game.execute("p", "claim", quest="q")
    assert not game.execute("p", "claim", quest="q")
    assert game.view()["players"]["p"]["gold"] == 50

def test_admin_commands(impl: Any) -> None:
    players = {
        "admin": {
            "name": "Admin", "energy": 10, "ore": 0,
            "gold": 0, "role": "admin",
        },
        "p": {
            "name": "Hero", "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        },
    }
    game = make_game(
        impl,
        players=players,
        quests={"q": {"name": "Old", "target": 3, "cost": 2, "reward": 10}},
    )
    assert game.execute("admin", "rename_player", player="p", name="New")
    assert game.execute("admin", "rename_quest", quest="q", name="New quest")
    assert game.execute("admin", "set_role", player="p", role="guest")
    state = game.view()
    assert state["players"]["p"]["name"] == "New"
    assert state["players"]["p"]["role"] == "guest"
    assert state["quests"]["q"]["name"] == "New quest"
    assert not game.execute("p", "rename_player", player="admin", name="X")
    assert game.view()["players"]["admin"]["name"] == "Admin"

def test_view_is_independent(impl: Any) -> None:
    game = make_game(impl, quests={"q": {"target": 3, "cost": 2, "reward": 10}})
    state = game.view()
    state["players"]["p"]["energy"] = 0
    state["quests"]["q"]["target"] = 999
    state["log"].append({"actor": "fake"})
    fresh = game.view()
    assert fresh["players"]["p"]["energy"] == 10
    assert fresh["quests"]["q"]["target"] == 3
    assert fresh["log"] == []

def test_report(impl: Any) -> None:
    game = make_game(
        impl,
        quests={"q": {"target": 1, "cost": 2, "reward": 10}},
    )
    game.execute("p", "accept", quest="q")
    game.execute("p", "party", party="party1", members=["p"], quest="q")
    game.execute("p", "march", party="party1")
    log = game.view()["log"]
    report = game.report("party1")
    assert isinstance(report, bytes)
    assert "Лина" in report.decode("utf-8")
    assert "энергия" in report.decode("utf-8")
    assert game.view()["log"] == log

def test_log_records_attempts(impl: Any) -> None:
    game = make_game(impl)
    assert not game.execute("p", "unknown")
    assert not game.execute("p", "craft", recipe="missing", item="i")
    log = game.view()["log"]
    assert len(log) == 2
    assert log[0]["command"] == "unknown"
    assert log[1]["command"] == "craft"
    assert all(entry["ok"] is False for entry in log)

def test_march_is_atomic(impl: Any) -> None:
    players = {
        "p1": {
            "name": "Лина", "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        },
        "p2": {
            "name": "Марк", "energy": 1, "ore": 0,
            "gold": 0, "role": "player",
        },
    }
    game = make_game(
        impl,
        players=players,
        quests={"q": {"target": 2, "cost": 4, "reward": 10}},
        abilities={"dash": {"charges": 2, "bonus": 1}},
    )
    game.execute("p1", "learn", ability="dash")
    for player in players:
        game.execute(player, "accept", quest="q")
    game.execute(
        "p1", "party", party="party1", members=["p1", "p2"], quest="q"
    )
    assert not game.execute("p1", "march", party="party1", ability="dash")
    state = game.view()
    assert state["players"]["p1"]["energy"] == 10
    assert state["players"]["p2"]["energy"] == 1
    assert state["players"]["p1"]["abilities"]["dash"] == 2
    assert state["parties"]["party1"]["steps"] == 0

def test_games_are_independent(impl: Any) -> None:
    game1 = make_game(impl)
    game2 = make_game(impl)
    game1.execute("p", "unknown")
    assert len(game1.view()["log"]) == 1
    assert game2.view()["log"] == []

def test_party_members_claim_rewards_independently(impl: Any) -> None:
    players = {
        "p1": {
            "name": "Лина", "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        },
        "p2": {
            "name": "Марк", "energy": 10, "ore": 0,
            "gold": 0, "role": "player",
        },
    }
    game = make_game(
        impl,
        players=players,
        quests={"q": {"target": 1, "cost": 1, "reward": 50}},
    )
    for player in players:
        assert game.execute(player, "accept", quest="q")
    assert game.execute("p1", "party", party="party1", members=["p1", "p2"], quest="q")
    assert game.execute("p1", "march", party="party1")
    assert game.execute("p1", "claim", quest="q")
    state = game.view()
    assert state["players"]["p1"]["gold"] == 50
    assert state["players"]["p2"]["gold"] == 0
    assert game.execute("p2", "claim", quest="q")
    state = game.view()
    assert state["players"]["p1"]["gold"] == 50
    assert state["players"]["p2"]["gold"] == 50
    assert not game.execute("p1", "claim", quest="q")