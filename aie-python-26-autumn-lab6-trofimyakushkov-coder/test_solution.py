from typing import Any

def test_accept_quest(impl: Any, state: dict[str, Any]) -> None:
    result = impl.accept(state, 3, 12)
    assert result == {"status": "ok", "reason": None}

def test_status_after_accept(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 12)
    assert impl.status(state, 3, 12) == 0

def test_unknown_quest(impl: Any, state: dict[str, Any]) -> None:
    result = impl.accept(state, 3, 999999)
    assert result == {"status": "denied", "reason": "unknown_quest"}

def test_abandon_zero_progress(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 12)
    result = impl.abandon(state, 3, 12)
    assert result == {"status": "ok", "reason": None}

def test_accept_already_active(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 12)
    result = impl.accept(state, 3, 12)
    assert result["reason"] == "already_active"

def test_accept_already_done(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 12)
    impl.report(state, 3, "wolf", 10)
    impl.turn_in(state, 3, 12)
    result = impl.accept(state, 3, 12)
    assert result["reason"] == "already_done"

def test_accept_locked(impl: Any, state: dict[str, Any]) -> None:
    result = impl.accept(state, 3, 15)
    assert result["reason"] == "locked"

def test_accept_limit(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.accept(state, 3, 4)
    impl.accept(state, 3, 7)
    result = impl.accept(state, 3, 9)
    assert result["reason"] == "limit"

def test_report_increases_progress(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.report(state, 3, "herb", 3)
    assert impl.status(state, 3, 2) == 3

def test_report_does_not_exceed_need(impl: Any, state: dict[str, Any]) -> None: 
    impl.accept(state, 3, 2)
    impl.report(state, 3, "herb", 10)
    assert impl.status(state, 3, 2) == 5

def test_report_only_affects_matching_event(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.report(state, 3, "wolf", 5)
    assert impl.status(state, 3, 2) == 0

def test_turn_in_success(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.report(state, 3, "herb", 5)
    result = impl.turn_in(state, 3, 2)
    assert result == {"status": "ok", "reason": None}

def test_in_not_ready(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    result = impl.turn_in(state, 3, 2)
    assert result["reason"] == "not_ready"

def test_turn_in_not_active(impl: Any, state: dict[str, Any]) -> None:
    result = impl.turn_in(state, 3, 2)
    assert result["reason"] == "not_active"

def test_abandon_remove_active_quest(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.abandon(state, 3, 2)
    assert impl.status(state, 3, 2) is None

def test_abandon_not_give_reward(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.report(state, 3, "herb", 5)
    gold_before = state["players"][3]["gold"]
    impl.abandon(state, 3, 2)
    assert impl.status(state, 3, 2) is None
    assert state["players"][3]["gold"] == gold_before

def test_journal_empty(impl: Any, state: dict[str, Any]) -> None:
    assert impl.journal(state, 3) == []

def test_journal_have_active_quest(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    assert impl.journal(state, 3) == [(2, "Травы для лекаря", 0, 5)]

def test_journal_update_progress(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.report(state, 3, "herb", 3)
    assert impl.journal(state, 3) == [(2, "Травы для лекаря", 3, 5)]

def test_hunters_empty(impl: Any, state: dict[str, Any]) -> None:
    assert impl.hunters(state, 2) == []

def test_hunters_have_player(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    assert impl.hunters(state, 2) == [3]

def test_hunters_sorted(impl: Any, state: dict[str, Any]) -> None:
    impl.accept(state, 3, 2)
    impl.accept(state, 1, 2)
    impl.accept(state, 7, 2)
    assert impl.hunters(state, 2) == [1, 3, 7]

def test_apply_patch_rename(impl: Any, state: dict[str, Any]) -> None:
    result = impl.apply_patch(state, {"rename": {2: "Травки"}, "remove": []})
    assert result == {"status": "ok", "reason": None}
    assert state["quests"][2]["title"] == "Травки"

def test_test_apply_patch_remove(impl: Any, state: dict[str, Any]) -> None:
    result = impl.apply_patch(state, {"rename": {}, "remove": [2]})
    assert result == {"status": "ok", "reason": None}
    assert 2 not in state["quests"]
    assert impl.hunters(state, 2) is None