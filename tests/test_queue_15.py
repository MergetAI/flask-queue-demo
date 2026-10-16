from flask import Flask


def test_sorted_template_names(tmp_path):
    directory = tmp_path / "templates"
    directory.mkdir()
    for name in ("z.html", "m.html", "a.html"):
        (directory / name).write_text(name)
    app = Flask(__name__, root_path=str(tmp_path))
    assert app.jinja_env.loader.list_templates() == ["a.html", "m.html", "z.html"]
