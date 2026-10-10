from flask import Blueprint


def test_blueprint_text_encoding(tmp_path):
    bp = Blueprint("editor", __name__, root_path=str(tmp_path))
    (tmp_path / "label").write_bytes("été".encode("latin-1"))
    with bp.open_resource("label", "r", encoding="latin-1") as f:
        assert f.read() == "été"
