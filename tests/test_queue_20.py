from flask import Flask
from werkzeug.routing import BaseConverter


def test_uppercase_converter():
    class Upper(BaseConverter):
        def to_python(self, value):
            return value.upper()
    app = Flask(__name__)
    app.url_map.converters["upper"] = Upper
    app.add_url_rule("/items/<upper:slug>", view_func=lambda slug: slug)
    assert app.test_client().get("/items/blue").data == b"BLUE"
