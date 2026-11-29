from flask import Flask


def test_options_policy():
    app = Flask(__name__)
    app.config["PROVIDE_AUTOMATIC_OPTIONS"] = False
    app.add_url_rule("/hello", view_func=lambda: "hello")
    assert app.test_client().options("/hello").status_code == 405
