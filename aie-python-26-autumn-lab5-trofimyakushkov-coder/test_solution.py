"""Ваши тесты. Реализацию получайте через impl, данные — через state и log.

Фикстуры описаны в API.md. Случаи для проверки выбираете вы.
"""
def test_whisper_success(impl, state):
    result = impl.whisper(state, "lina", "Marat", "Привет")
    assert result == {"status": "ok", "reason": None}
    assert state["players"]["marat"]["messages"] == [{"sender": "lina", "text": "Привет"}]

def test_whisper_player_not_found(impl, state):
    result = impl.whisper(state, "lina", "Unknown", "Привет")
    assert result == {"status": "denied", "reason": "player_not_found"}
    for player in state["players"].values():
        assert player["messages"] == []

def test_nickname_search_case_sensitive(impl, state):
    result = impl.whisper(state, "lina", "ada", "Привет")
    assert result == {"status": "ok", "reason": None}
    assert state["players"]["ada_lower"]["messages"] == [{"sender": "lina", "text": "Привет"}]
    assert state["players"]["ada"]["messages"] == []

def test_whisper_to_self(impl, state):
    result = impl.whisper(state, "lina", "Lina", "Привет")
    assert result == {"status": "ok", "reason": None}
    assert state["players"]["lina"]["messages"] == [{"sender": "lina", "text": "Привет"}]

def test_whisper_preserve_spaces_quotes_slashes(impl, state):
    result = impl.whisper(state, "lina", "Marat", " привет 'приятель' /guild disband ")
    assert result == {"status": "ok", "reason": None}
    assert state["players"]["marat"]["messages"] == [{"sender": "lina", "text": " привет 'приятель' /guild disband "}]

def test_kick_member_by_master(impl, state):
    state["players"]["marat"]["role"] = "member"
    result = impl.kick(state, "lina", "Marat")
    assert result == {"status": "ok", "reason": None}
    assert "marat" not in state["guilds"]["dawn"]["members"]
    assert state["players"]["marat"]["guild"] is None
    assert state["players"]["marat"]["role"] is None

def test_kick_member_by_officer(impl, state):
    result = impl.kick(state, "marat", "Sir Lancelot")
    assert result == {"status": "ok", "reason": None}
    assert "lancelot" not in state["guilds"]["dawn"]["members"]
    assert state["players"]["lancelot"]["guild"] is None
    assert state["players"]["lancelot"]["role"] is None

def test_kick_officer_by_officer(impl, state):
    result = impl.kick(state, "marat", "Marat")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert "marat" in state["guilds"]["dawn"]["members"]
    assert state["players"]["marat"]["guild"] == "dawn"
    assert state["players"]["marat"]["role"] == "officer"

def test_kick_member_cannot(impl, state):
    result = impl.kick(state, "lancelot", "Ada")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert "ada" in state["guilds"]["dawn"]["members"]
    assert state["players"]["ada"]["guild"] == "dawn"
    assert state["players"]["ada"]["role"] == "member"

def test_kick_master_by_master(impl, state):
    state["players"]["marat"]["role"] = "master"
    result = impl.kick(state, "lina", "Marat")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert "marat" in state["guilds"]["dawn"]["members"]
    assert state["players"]["marat"]["guild"] == "dawn"
    assert state["players"]["marat"]["role"] == "master"

def test_kick_officer_by_master(impl, state):
    result = impl.kick(state, "lina", "Marat")
    assert result == {"status": "ok", "reason": None}
    assert "marat" not in state["guilds"]["dawn"]["members"]
    assert state["players"]["marat"]["guild"] is None
    assert state["players"]["marat"]["role"] is None

def test_kick_player_not_found(impl, state):
    result = impl.kick(state, "lina", "Unknown")
    assert result == {"status": "denied", "reason": "player_not_found"}
    assert state["guilds"]["dawn"]["members"] == ["lina", "marat", "lancelot", "ada"]

def test_kick_player_from_another_guild(impl, state):
    result = impl.kick(state, "lina", "Mira")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert "mira" in state["guilds"]["night"]["members"]
    assert state["players"]["mira"]["guild"] == "night"
    assert state["players"]["mira"]["role"] == "master"

def test_kick_player_without_guild(impl, state):
    result = impl.kick(state, "lina", "Guest")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert state["players"]["guest"]["guild"] is None
    assert state["players"]["guest"]["role"] is None

def test_disband_by_master(impl, state):
    result = impl.disband(state, "lina")
    assert result == {"status": "ok", "reason": None}
    assert "dawn" not in state["guilds"]
    for player_id in ["lina", "marat", "lancelot", "ada"]:
        assert state["players"][player_id]["guild"] is None
        assert state["players"][player_id]["role"] is None

def test_disband_by_officer(impl, state):
    result = impl.disband(state, "marat")
    assert result == {"status": "denied", "reason": "forbidden"}
    assert "dawn" in state["guilds"]
    for player_id in ["lina", "marat", "lancelot", "ada"]:
        assert state["players"][player_id]["guild"] == "dawn"