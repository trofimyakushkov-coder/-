"""Готовая фикстура. Автопроверка использует исходную копию файла."""
import importlib

import pytest


def pytest_addoption(parser):
    parser.addoption("--impl", default="solution", help="модуль проверяемой реализации")


@pytest.fixture
def impl(request):
    return importlib.import_module(request.config.getoption("--impl"))
