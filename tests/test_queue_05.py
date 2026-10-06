from flask.cli import load_dotenv


def test_custom_filenames(tmp_path, monkeypatch):
    from os import environ
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("QUEUE_DEMO_TIER", raising=False)
    (tmp_path / ".local-env").write_text("QUEUE_DEMO_TIER=nightly\n")
    assert load_dotenv(filenames=(".local-env",))
    assert environ["QUEUE_DEMO_TIER"] == "nightly"
