from flask import Flask, request


def test_request_id_roundtrip():
    app = Flask(__name__)
    @app.get("/trace")
    def trace():
        return "", {"X-Request-ID": request.headers["X-Request-ID"]}
    assert app.test_client().get("/trace", headers={"X-Request-ID": "case-42"}).headers["X-Request-ID"] == "case-42"
