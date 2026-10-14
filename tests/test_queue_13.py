from flask import Flask, request


def test_json_accept_header():
    app = Flask(__name__)
    app.add_url_rule("/", view_func=lambda: {"accept": request.accept_mimetypes.best, "tag": request.headers["X-Tag"]})
    assert app.test_client().get_json("/", headers={"X-Tag": "a"}).json == {"accept": "application/json", "tag": "a"}
