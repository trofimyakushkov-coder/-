"""Граница автопроверки: INTERFACE.md. Игровой код разместите в своих модулях.

GameAdapter показывает сигнатуры; класс можно заменить своим адаптером.
"""
from copy import deepcopy
from domain.models import GameState
from aplication.game import Game
from typing import Any


class GameAdapter:
    def __init__(self, data: dict[str, Any]) -> None:
        self.state = GameState(data)
        self.game = Game(self.state)


    def execute(self, actor: str, command: str, **args: Any) -> bool:
        """Вызвать команду, вернуть bool и записать результат в журнал."""
        return self.game.execute(actor, command, **args)


    def view(self) -> dict[str, Any]:
        """Вернуть независимый снимок состояния."""
        return deepcopy(self.state.view())


    def report(self, party: str) -> bytes | None:
        """Вернуть UTF-8 bytes завершённого отчёта либо None."""
        return self.game.report(party)


def create_game(data: dict[str, Any]) -> GameAdapter:
    """Создать независимую игру из контрольных данных; вернуть объект execute/view/report."""
    return GameAdapter(data)
