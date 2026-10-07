from flask import Flask
from flask.cli import routes_command


def test_route_prefix():
    app = Flask(__name__)
    app.add_url_rule("/hello", endpoint="hello", view_func=lambda: "hello")
    result = app.test_cli_runner().invoke(routes_command, ["--endpoint-prefix", "hel"])
    assert result.exit_code == 0
    assert "hello" in result.output and "static" not in result.output
