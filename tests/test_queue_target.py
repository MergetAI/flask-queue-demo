from flask import Flask
from flask.cli import load_dotenv


def test_dotenv_file_encoding(tmp_path, monkeypatch):
    from os import environ
    path = tmp_path / "settings"
    path.write_bytes("QUEUE_DEMO_CITY=Montréal\n".encode("latin-1"))
    monkeypatch.delenv("QUEUE_DEMO_CITY", raising=False)
    assert load_dotenv(path, encoding="latin-1")
    assert environ["QUEUE_DEMO_CITY"] == "Montréal"


def test_resource_raw_newlines(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "lines").write_bytes(b"first\r\nsecond")
    with app.open_resource("lines", "r", newline="") as stream:
        assert stream.read() == "first\r\nsecond"
