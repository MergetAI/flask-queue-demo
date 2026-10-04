from flask import Flask


def test_application_resource_encoding(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "names").write_bytes("café".encode("latin-1"))
    with app.open_resource("names", "r", encoding="latin-1") as f:
        assert f.read() == "café"
