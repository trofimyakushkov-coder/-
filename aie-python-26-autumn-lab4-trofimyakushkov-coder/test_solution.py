"""Ваши тесты. Реализацию берите из фикстуры impl, персонажей — из chars (см. conftest.py):

    python3 -m pytest -q                          # на вашем solution.py — должно быть зелёным
    python3 -m pytest -q --impl valera_adapter    # на коде Валеры — должно быть красным

Что нужно проверить — в README; количество тестов не фиксировано.
"""
import pytest

def test_three_fires_hit_differently(impl, chars):
    sonya, marat = chars("Соня", "Марат")
    book = impl.book_for(sonya)
    dmg = [impl.cast(book, name, sonya, marat, log=[])[0] for name in ("fire10", "fire20", "fire40")]
    assert dmg == [10, 20, 40]

def test_nova_charges_independent(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    lina_book = impl.book_for(lina)
    for i in range(3):
        assert impl.cast(sonya_book, "nova", sonya, lina, log=[]) is not None
    assert impl.cast(sonya_book, "nova", sonya, lina, log=[]) is None
    assert impl.cast(lina_book, "nova", sonya, sonya, log=[]) is not None

def test_two_battles_different_logs(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    log1 = []
    impl.cast(sonya_book, "strike", sonya, lina, log=log1)
    lina_book = impl.book_for(lina)
    log2 = []
    impl.cast(sonya_book, "strike", sonya, lina, log=log2)
    assert len(log1) == 1
    assert len(log1) == 1
    assert log1 is not log2

def test_learn_rejects_submission_with_incorrect_signature(impl):
    def bed_move(user, target):
        pass
    book = {}
    with pytest.raises(TypeError):
        impl.learn(book, bed_move)

def test_cast_not_accept_positional_crit(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    with pytest.raises(TypeError):
        impl.cast(sonya_book, "strike",sonya, lina, True, log=[])

def test_critical_strike_hits_harder_when_crit_True(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    normal = impl.cast(sonya_book, "critical_strike", sonya, lina, log=[], crit=False)
    critical = impl.cast(sonya_book, "critical_strike", sonya, lina, log=[], crit=True)
    assert critical[0] > normal[0]

def test_call_without_arguments_returns_None(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    sonya["mana"] = 0
    hp_enemy = lina["hp"]
    result = impl.cast(sonya_book, "critical_strike", sonya, lina, log=[])
    assert result is None
    assert lina["hp"] == hp_enemy

def test_status_applies_effects(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    result = impl.cast(sonya_book, "status", sonya, lina, log=[], burn=True, poison=True)
    assert isinstance(result, tuple)
    assert lina["effects"]["burn"] is True
    assert lina["effects"]["poison"] is True

def test_stike_han(impl, chars):
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    lina["hp"] = 90
    sonya["mana"] = 6
    result = impl.cast(sonya_book, "nova", sonya, lina, log=[])
    assert result is not None
    assert lina["hp"] == 60
    
def test_stike_han2(impl, chars):        #<-------------
    sonya, lina = chars("Соня", "Лина")
    sonya_book = impl.book_for(sonya)
    lina["hp"] = 90
    result = impl.cast(sonya_book, "strike", sonya, lina, log=[])
    assert result is not None
    assert lina["hp"] == 80
    result = impl.cast(sonya_book, "strike", sonya, lina, log=[])
    assert lina["hp"] == 70
    result = impl.cast(sonya_book, "strike", sonya, lina, log=[])
    assert lina["hp"] == 60
    result = impl.cast(sonya_book, "strike", sonya, lina, log=[])
    assert lina["hp"] == 50

def test_status_hana(impl, chars):
    sonya, lina, marat = chars("Соня", "Лина", "Марат")
    sonya_book = impl.book_for(sonya)
    lina["hp"] = 90
    marat["hp"] = 90
    sonya["mana"] = 6
    result = impl.cast(sonya_book, "status", sonya, lina, marat, log=[], burn=True)
    assert result is not None
    assert lina["effects"]["burn"] is True
    assert marat["effects"]["burn"] is True

