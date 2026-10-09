from flask import Flask, request


def test_client_environ_defaults():
    app = Flask(__name__)
    app.add_url_rule("/", view_func=lambda: request.environ["QUEUE_LABEL"])
    client = app.test_client(environ_defaults={"QUEUE_LABEL": "nightly"})
    assert client.get("/").data == b"nightly"
