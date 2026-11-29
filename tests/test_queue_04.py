from flask import Flask, request


def test_json_post():
    app = Flask(__name__)
    app.add_url_rule("/", methods=["POST"], view_func=lambda: request.get_json())
    assert app.test_client().post_json("/", {"ready": True}).json == {"ready": True}
