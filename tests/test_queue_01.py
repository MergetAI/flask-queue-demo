from flask.cli import load_dotenv


def test_explicit_override(tmp_path, monkeypatch):
    from os import environ
    path = tmp_path / "setting.env"
    path.write_text("QUEUE_DEMO_COLOR=blue\n")
    monkeypatch.setenv("QUEUE_DEMO_COLOR", "red")
    assert load_dotenv(path)
    assert environ["QUEUE_DEMO_COLOR"] == "red"
    assert load_dotenv(path, override=True)
    assert environ["QUEUE_DEMO_COLOR"] == "blue"
