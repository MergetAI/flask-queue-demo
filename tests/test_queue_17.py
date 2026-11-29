from types import ModuleType
from flask import Flask
from flask.cli import find_best_app


def test_build_factory():
    module = ModuleType("example")
    module.build_app = lambda: Flask(__name__)
    assert isinstance(find_best_app(module), Flask)
