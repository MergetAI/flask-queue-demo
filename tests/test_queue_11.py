from flask import Flask


def test_config_from_app_resource(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "settings.json").write_text('{"EDITOR_MODE": "review", "ignored": true}')
    assert app.config.from_json_resource(app, "settings.json")
    assert app.config["EDITOR_MODE"] == "review"
    assert "ignored" not in app.config
