import pytest
from flask import Flask


def test_invalid_method_item():
    app = Flask(__name__)
    with pytest.raises(TypeError, match="Route methods must be strings, got int"):
        app.add_url_rule("/bad", methods=["GET", 4], view_func=lambda: "")
