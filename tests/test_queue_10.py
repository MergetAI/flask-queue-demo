from flask import Flask
from flask.cli import routes_command


def test_list_post_routes():
    app = Flask(__name__)
    app.add_url_rule("/save", methods=["POST"], endpoint="save", view_func=lambda: "")
    result = app.test_cli_runner().invoke(routes_command, ["--method", "post"])
    assert result.exit_code == 0
    assert "save" in result.output and "static" not in result.output
