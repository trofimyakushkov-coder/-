"""Напишите тесты. Реализация доступна через фикстуру impl."""
def test_adventure_energy(impl):
    player = impl.Adventurer("Лина")
    assert player.energy == 100

def test_spend(impl):
    player = impl.Adventurer("Лина", 50)
    assert player.spend(20) is True
    assert player.energy == 30
    assert player.spend(30) is True
    assert player.energy == 0
    assert player.spend(10) is False
    assert player.energy == 0

def test_recover(impl):
    player = impl.Adventurer("Лина", 10)
    player.recover(10)
    assert player.energy == 20
    player.recover(999999)
    assert player.energy == 100

def test_spend_zero(impl):
    player = impl.Adventurer("Лина", 50)
    assert player.spend(0) is True
    assert player.energy == 50

def test_recover_return_none(impl):
    player = impl.Adventurer("Лина", 50)
    assert player.recover(10) is None

def test_recover_limit(impl):
    player = impl.Adventurer("Лина", 90)
    player.recover(20)
    assert player.energy == 100

def test_expedition_initial_state(impl):
    trip = impl.Expedition([])
    assert trip.state == "open"

def test_expedition_remove_duplicate(impl):
    lina = impl.Adventurer("Лина", 50)
    trip = impl.Expedition([lina, lina])
    assert trip.report() == [("Лина", 50)]

def test_expedition_keeps_different_objects(impl):
    lina1 = impl.Adventurer("Лина", 50)
    lina2 = impl.Adventurer("Лина", 50)
    trip = impl.Expedition([lina1, lina2])
    assert trip.report() == [("Лина", 50), ("Лина", 50)]

def test_expedition_copies_list(impl):
    lina = impl.Adventurer("Лина", 50)
    marat = impl.Adventurer("Марат", 40)
    members = [lina, marat]
    trip = impl.Expedition(members)
    members.clear()
    assert trip.report() == [("Лина", 50), ("Марат", 40)]

def test_march_success(impl):
    lina = impl.Adventurer("Лина", 50)
    marat = impl.Adventurer("Марат", 40)
    trip = impl.Expedition([lina, marat])
    assert trip.march(10) is True
    assert lina.energy == 40
    assert marat.energy == 30
    assert trip.state == "open"

def test_march_not_enough_energy(impl):
    lina = impl.Adventurer("Лина", 50)
    marat = impl.Adventurer("Марат", 5)
    trip = impl.Expedition([lina, marat])
    assert trip.march(10) is False
    assert lina.energy == 50
    assert marat.energy == 5

def test_empty_expedition(impl):
    trip = impl.Expedition([])
    assert trip.march(0) is False

def test_close(impl):
    trip = impl.Expedition([])
    assert trip.close() is True
    assert trip.state == "closed"
    assert trip.close() is False

def test_closed_expedition(impl):
    lina = impl.Adventurer("Лина", 50)
    trip = impl.Expedition([lina])
    trip.close()
    assert trip.march(0) is False
    assert lina.energy == 50

def test_report_independent(impl):
    lina = impl.Adventurer("Лина", 50)
    trip = impl.Expedition([lina])
    old_report = trip.report()
    old_report.append(("Гоша", 100))
    assert trip.report() == [("Лина", 50)]
    lina.spend(10)
    assert old_report == [("Лина", 50), ("Гоша", 100)]
    assert trip.report() == [("Лина", 40)]

def test_shared_adventurer(impl):
    lina = impl.Adventurer("Лина", 50)
    trip1 = impl.Expedition([lina])
    trip2 = impl.Expedition([lina])
    assert trip1.march(10) is True
    assert trip2.report() == [("Лина", 40)]