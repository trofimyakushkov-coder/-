"""Напишите проверки через фикстуру impl: impl.create_game(data).
Можно добавлять test_*.py и помощники в tests/. Контракт: INTERFACE.md.
Запуск: python -m pytest -q
"""

def test_craft_success(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {"sword": {"cost": 3, "power": 2}},
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    result = game.execute("p", "craft", recipe="sword", item="sword_1")
    state = game.view()
    assert result is True
    assert state["players"]["p"]["ore"] == 7
    assert "sword_1" in state["players"]["p"]["inventory"]
    assert state["items"]["sword_1"] == {
        "owner": "p",
        "recipe": "sword",
        "power": 2,
    }
    assert state["log"][-1] == {
        "actor": "p",
        "command": "craft",
        "ok": True,
    }

def test_craft_not_enough_ore(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 30,
                "ore": 2,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {"sword": {"cost": 3, "power": 2}},
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    result = game.execute("p", "craft", recipe="sword", item="sword_1")
    state = game.view()
    assert result is False
    assert state["players"]["p"]["ore"] == 2
    assert state["players"]["p"]["inventory"] == []
    assert "sword_1" not in state["items"]

def test_craft_duplicate_item(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {"sword": {"cost": 3, "power": 2}},
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    assert game.execute(
        "p", "craft", recipe="sword", item="sword_1"
    ) is True
    ore_before = game.view()["players"]["p"]["ore"]
    result = game.execute(
        "p", "craft", recipe="sword", item="sword_1"
    )
    state = game.view()
    assert result is False
    assert state["players"]["p"]["ore"] == ore_before
    assert state["players"]["p"]["inventory"] == ["sword_1"]


def test_equip_replaces_old_item(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {
            "sword": {"cost": 1, "power": 2},
            "axe": {"cost": 1, "power": 3},
        },
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    game.execute("p", "craft", recipe="sword", item="sword_1")
    game.execute("p", "craft", recipe="axe", item="axe_1")
    assert game.execute("p", "equip", item="sword_1") is True
    assert game.execute("p", "equip", item="axe_1") is True
    state = game.view()
    player = state["players"]["p"]
    assert player["equipped"] == "axe_1"
    assert player["inventory"] == ["sword_1"]

def test_learn_ability(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Hero",
                "energy": 10,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {},
        "abilities": {"fireball": {"charges": 3}},
    })
    assert game.execute("p1", "learn", ability="fireball") is True
    view = game.view()
    assert view["players"]["p1"]["abilities"] == {"fireball": 3}

def test_save_build(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Hero",
                "energy": 10,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {"sword": {"cost": 2, "power": 5}},
        "quests": {},
        "abilities": {},
    })
    assert game.execute("p1", "craft", recipe="sword", item="sword_1") is True
    assert game.execute("p1", "equip", item="sword_1") is True
    assert game.execute("p1", "save_build", build="build_1") is True
    result = game.view()["builds"]["build_1"]
    assert result == {
        "player": "p1",
        "energy": 10,
        "equipment": {"owner": "p1", "recipe": "sword", "power": 5},
    }

def test_accept_quest(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Hero",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {"dragon": {"name": "Dragon", "target": 5, "reward": 10}},
        "abilities": {},
    })
    assert game.execute("p1", "accept", quest="dragon") is True
    assert game.view()["progress"]["p1"]["dragon"] == {"steps": 0, "rewarded": False}

def test_create_party(impl):
    data = {
        "players": {
            "p1": {"name": "Алекс", "energy": 10, "ore": 5, "gold": 0, "role": "player"},
            "p2": {"name": "Борис", "energy": 10, "ore": 5, "gold": 0, "role": "player"},
        },
        "recipes": {},
        "quests": {"q1": {"name": "Поход", "target": 5, "reward": 10}},
        "abilities": {},
    }
    game = impl.create_game(data)
    assert game.execute("p1", "accept", quest="q1")
    assert game.execute("p2", "accept", quest="q1")
    assert game.execute(
        "p1", "party",
        party="party1",
        members=["p1", "p2"],
        quest="q1",
    )
    result = game.view()
    assert result["parties"]["party1"]["members"] == ["p1", "p2"]
    assert result["parties"]["party1"]["quest"] == "q1"

def test_march(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Hero",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            },
            "p2": {
                "name": "Friend",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            },
        },
        "recipes": {},
        "quests": {
            "q1": {
                "name": "Dragon",
                "target": 3,
                "cost": 4,
                "reward": 10,
            }
        },
        "abilities": {},
    })
    game.execute("p1", "accept", quest="q1")
    game.execute("p2", "accept", quest="q1")
    game.execute(
        "p1", "party",
        party="party1",
        members=["p1", "p2"],
        quest="q1",
    )
    assert game.execute("p1", "march", party="party1") is True
    view = game.view()
    assert view["players"]["p1"]["energy"] == 6
    assert view["players"]["p2"]["energy"] == 6
    assert view["parties"]["party1"]["steps"] == 1
    assert view["progress"]["p1"]["q1"]["steps"] == 1
    assert view["progress"]["p2"]["q1"]["steps"] == 1

def test_claim_quest(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Hero",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {
            "q1": {
                "name": "Dragon",
                "target": 1,
                "cost": 2,
                "reward": 50,
            }
        },
        "abilities": {},
    })
    game.execute("p1", "accept", quest="q1")
    game.execute("p1", "party", party="party1", members=["p1"], quest="q1")
    game.execute("p1", "march", party="party1")
    assert game.execute("p1", "claim", quest="q1") is True
    assert game.view()["players"]["p1"]["gold"] == 50
    assert game.execute("p1", "claim", quest="q1") is False
    assert game.view()["players"]["p1"]["gold"] == 50

def test_admin_commands(impl):
    game = impl.create_game({
        "players": {
            "p1": {
                "name": "Admin",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "admin",
            },
            "p2": {
                "name": "Hero",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            },
        },
        "recipes": {},
        "quests": {
            "q1": {
                "name": "Old quest",
                "target": 3,
                "cost": 2,
                "reward": 10,
            }
        },
        "abilities": {},
    })
    assert game.execute("p1", "rename_player", player="p2", name="New Hero") is True
    assert game.execute("p1", "rename_quest", quest="q1", name="New quest") is True
    assert game.execute("p1", "set_role", player="p2", role="guest") is True
    view = game.view()
    assert view["players"]["p2"]["name"] == "New Hero"
    assert view["players"]["p2"]["role"] == "guest"
    assert view["quests"]["q1"]["name"] == "New quest"
    assert game.execute("p2", "rename_player", player="p1", name="Hacked") is False
    assert game.view()["players"]["p1"]["name"] == "Admin"

def test_view_independent(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 30,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {"q": {"target": 3, "cost": 2, "reward": 10}},
        "abilities": {},
    }
    game = impl.create_game(data)
    state = game.view()
    state["players"]["p"]["energy"] = 0
    state["quests"]["q"]["target"] = 999
    state["log"].append({"actor": "fake", "command": "fake", "ok": False})
    fresh_state = game.view()
    assert fresh_state["players"]["p"]["energy"] == 30
    assert fresh_state["quests"]["q"]["target"] == 3
    assert fresh_state["log"] == []

def test_report(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {
            "q": {"target": 1, "cost": 2, "reward": 10}
        },
        "abilities": {},
    }
    game = impl.create_game(data)
    game.execute("p", "accept", quest="q")
    game.execute("p", "party", party="party1", members=["p"], quest="q")
    game.execute("p", "march", party="party1")
    log_before = game.view()["log"]
    report = game.report("party1")
    assert isinstance(report, bytes)
    report_text = report.decode("utf-8")
    assert "party1" in report_text
    assert "Лина" in report_text
    assert "энергия" in report_text
    assert game.view()["log"] == log_before

def test_log_records_every_attempt(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    result1 = game.execute("p", "unknown_command")
    result2 = game.execute("p", "craft", recipe="missing", item="item1")
    log = game.view()["log"]
    assert result1 is False
    assert result2 is False
    assert len(log) == 2
    assert log[0] == {
        "actor": "p",
        "command": "unknown_command",
        "ok": False,
    }
    assert log[1] == {
        "actor": "p",
        "command": "craft",
        "ok": False,
    }

def test_march_atomic(impl):
    data = {
        "players": {
            "p1": {
                "name": "Лина",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            },
            "p2": {
                "name": "Марк",
                "energy": 1,
                "ore": 0,
                "gold": 0,
                "role": "player",
            },
        },
        "recipes": {},
        "quests": {
            "q": {"target": 2, "cost": 4, "reward": 10}
        },
        "abilities": {
            "dash": {"charges": 2, "bonus": 1}
        },
    }
    game = impl.create_game(data)
    game.execute("p1", "learn", ability="dash")
    game.execute("p1", "accept", quest="q")
    game.execute("p2", "accept", quest="q")
    game.execute(
        "p1",
        "party",
        party="party1",
        members=["p1", "p2"],
        quest="q",
    )
    result = game.execute("p1", "march", party="party1", ability="dash")
    state = game.view()
    assert result is False
    assert state["players"]["p1"]["energy"] == 10
    assert state["players"]["p2"]["energy"] == 1
    assert state["players"]["p1"]["abilities"]["dash"] == 2
    assert state["parties"]["party1"]["steps"] == 0
    assert state["progress"]["p1"]["q"]["steps"] == 0
    assert state["progress"]["p2"]["q"]["steps"] == 0

def test_games_independent(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 10,
                "ore": 0,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {},
        "quests": {},
        "abilities": {},
    }
    game1 = impl.create_game(data)
    game2 = impl.create_game(data)
    game1.execute("p", "accept", quest="missing")
    assert game1.view()["log"] != game2.view()["log"]
    assert game2.view()["log"] == []

def test_saved_build_is_snapshot(impl):
    data = {
        "players": {
            "p": {
                "name": "Лина",
                "energy": 10,
                "ore": 10,
                "gold": 0,
                "role": "player",
            }
        },
        "recipes": {
            "r1": {"cost": 1, "power": 2},
            "r2": {"cost": 1, "power": 5},
        },
        "quests": {},
        "abilities": {},
    }
    game = impl.create_game(data)
    game.execute("p", "craft", recipe="r1", item="i1")
    game.execute("p", "craft", recipe="r2", item="i2")
    game.execute("p", "equip", item="i1")
    game.execute("p", "save_build", build="b1")
    game.execute("p", "equip", item="i2")
    assert game.view()["builds"]["b1"]["equipment"]["power"] == 2