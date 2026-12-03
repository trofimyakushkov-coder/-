"""Готовые фикстуры. Автопроверка использует исходную копию этого файла."""
import importlib
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def pytest_addoption(parser):
    parser.addoption("--impl", default="solution", help="модуль проверяемой реализации")


@pytest.fixture
def impl(request):
    return importlib.import_module(request.config.getoption("--impl"))


@pytest.fixture
def world():
    """Свежие записи из world.json: списки игроков и заданий."""
    return json.loads((HERE / "world.json").read_text(encoding="utf-8"))


@pytest.fixture
def state(impl, world):
    """Новый сервер с выданным миром: impl.new_state(world)."""
    return impl.new_state(world)
