from flask import Flask


def test_instance_resource_roundtrip(tmp_path):
    app = Flask(__name__, instance_path=str(tmp_path))
    with app.open_instance_resource("label", "w", encoding="latin-1") as f:
        f.write("été")
    assert (tmp_path / "label").read_bytes() == "été".encode("latin-1")
