from flask.helpers import get_load_dotenv


def test_skip_flag_with_padding(monkeypatch):
    monkeypatch.setenv("FLASK_SKIP_DOTENV", " False ")
    assert get_load_dotenv() is True
