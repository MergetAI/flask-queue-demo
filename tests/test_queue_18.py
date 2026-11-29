from typing import get_type_hints
from click.testing import Result
from flask.testing import FlaskCliRunner


def test_runner_return_type():
    assert get_type_hints(FlaskCliRunner.invoke)["return"] is Result
