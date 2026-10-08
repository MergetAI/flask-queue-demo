from flask import Blueprint, Flask


def test_blueprint_readonly_rule():
    bp = Blueprint("api", __name__)
    def ready():
        return "ready"
    bp.add_readonly_rule("/ready", ready)
    app = Flask(__name__)
    app.register_blueprint(bp)
    client = app.test_client()
    assert client.get("/ready").data == b"ready"
    assert "GET" in client.options("/ready").allow
