"""Public Flask replay scenario descriptions and authored patches."""
from dataclasses import dataclass

@dataclass
class Change:
    key: str
    title: str
    area: str
    intent: str
    edits: list
    test: str
    inspiration: str = ""

APP = "src/flask/app.py"
BP = "src/flask/blueprints.py"
CLI = "src/flask/cli.py"
ROUTER = "src/flask/sansio/app.py"
CLIENT = "src/flask/testing.py"
HELPERS = "src/flask/helpers.py"
CONFIG = "src/flask/config.py"
TEMPLATES = "src/flask/templating.py"
DOTENV = 'def load_dotenv(path: str | os.PathLike[str] | None = None) -> bool:'
RESOURCE = 'def open_resource(self, resource: str, mode: str = "rb") -> t.IO[t.AnyStr]:'
OPEN_RESOURCE = 'return open(os.path.join(self.root_path, resource), mode)'
CHOICE = 'def routes_command(sort: str, all_methods: bool) -> None:'
ALL_RULES = 'rules = list(current_app.url_map.iter_rules())'
def edit(path, before, after):
    return path, before, after

changes = [
Change('dotenv-explicit-override','Allow an explicit dotenv file to replace existing values','CLI and dotenv',
'Preserve existing environment variables by default and offer an opt-in override for an explicit file.',[
edit(CLI,DOTENV,'def load_dotenv(path: str | os.PathLike[str] | None = None, *, override: bool = False) -> bool:'),
edit(CLI,'return dotenv.load_dotenv(path, encoding="utf-8")','return dotenv.load_dotenv(path, encoding="utf-8", override=override)')],
'''from flask.cli import load_dotenv


def test_explicit_override(tmp_path, monkeypatch):
    from os import environ
    path = tmp_path / "setting.env"
    path.write_text("QUEUE_DEMO_COLOR=blue\\n")
    monkeypatch.setenv("QUEUE_DEMO_COLOR", "red")
    assert load_dotenv(path)
    assert environ["QUEUE_DEMO_COLOR"] == "red"
    assert load_dotenv(path, override=True)
    assert environ["QUEUE_DEMO_COLOR"] == "blue"
''',"https://github.com/pallets/flask/pull/5628"),
Change('automatic-options-policy','Make automatic OPTIONS configurable across the app','Routing and OPTIONS',
'Allow apps to opt out of framework-provided OPTIONS responses while preserving the default.',[
edit(APP,'"TRAP_HTTP_EXCEPTIONS": False,','"TRAP_HTTP_EXCEPTIONS": False,\n            "PROVIDE_AUTOMATIC_OPTIONS": True,'),
edit(ROUTER,'if "OPTIONS" not in methods:', 'if "OPTIONS" not in methods and self.config["PROVIDE_AUTOMATIC_OPTIONS"]:')],
'''from flask import Flask


def test_options_policy():
    app = Flask(__name__)
    app.config["PROVIDE_AUTOMATIC_OPTIONS"] = False
    app.add_url_rule("/hello", view_func=lambda: "hello")
    assert app.test_client().options("/hello").status_code == 405
''',"https://github.com/pallets/flask/pull/5496"),
Change('app-resource-encoding','Let app resources specify a text encoding','App and blueprint resources',
'Read non-UTF-8 app resources in text mode without reopening the path outside Flask.',[
edit(APP,RESOURCE,'def open_resource(self, resource: str, mode: str = "rb", *, encoding: str | None = None) -> t.IO[t.AnyStr]:'),
edit(APP,OPEN_RESOURCE,'return open(os.path.join(self.root_path, resource), mode, encoding=encoding)')],
'''from flask import Flask


def test_application_resource_encoding(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "names").write_bytes("café".encode("latin-1"))
    with app.open_resource("names", "r", encoding="latin-1") as f:
        assert f.read() == "café"
''',"https://github.com/pallets/flask/pull/5504"),
Change('test-client-json','Add a JSON POST shortcut to the test client','Test client',
'Exercise the same JSON request machinery as post(..., json=...) through a shorter method.',[
edit(CLIENT,'    @contextmanager\n    def session_transaction(','''    def post_json(self, path: str, payload: t.Any, **kwargs: t.Any) -> TestResponse:
        """Send a JSON body to a POST endpoint."""
        return self.post(path, json=payload, **kwargs)

    @contextmanager
    def session_transaction(''')],
'''from flask import Flask, request


def test_json_post():
    app = Flask(__name__)
    app.add_url_rule("/", methods=["POST"], view_func=lambda: request.get_json())
    assert app.test_client().post_json("/", {"ready": True}).json == {"ready": True}
'''),
Change('dotenv-filenames','Allow callers to choose default dotenv filenames','CLI and dotenv',
'Let test and deployment tooling select and order the default dotenv files it discovers.',[
edit(CLI,DOTENV,'def load_dotenv(path: str | os.PathLike[str] | None = None, *, filenames: tuple[str, ...] = (".env", ".flaskenv")) -> bool:'),
edit(CLI,'for name in (".env", ".flaskenv"):', 'for name in filenames:')],
'''from flask.cli import load_dotenv


def test_custom_filenames(tmp_path, monkeypatch):
    from os import environ
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("QUEUE_DEMO_TIER", raising=False)
    (tmp_path / ".local-env").write_text("QUEUE_DEMO_TIER=nightly\\n")
    assert load_dotenv(filenames=(".local-env",))
    assert environ["QUEUE_DEMO_TIER"] == "nightly"
'''),
Change('routes-filter-endpoint','Filter the routes command by endpoint prefix','CLI and dotenv',
'Limit a routes listing to one blueprint or endpoint namespace.',[
edit(CLI,'@with_appcontext\n'+CHOICE,'@click.option("--endpoint-prefix", default="", help="Only show matching endpoint names.")\n@with_appcontext\ndef routes_command(sort: str, all_methods: bool, endpoint_prefix: str) -> None:'),
edit(CLI,ALL_RULES,'rules = [r for r in current_app.url_map.iter_rules() if r.endpoint.startswith(endpoint_prefix)]')],
'''from flask import Flask
from flask.cli import routes_command


def test_route_prefix():
    app = Flask(__name__)
    app.add_url_rule("/hello", endpoint="hello", view_func=lambda: "hello")
    result = app.test_cli_runner().invoke(routes_command, ["--endpoint-prefix", "hel"])
    assert result.exit_code == 0
    assert "hello" in result.output and "static" not in result.output
'''),
Change('blueprint-options-control','Provide a blueprint-level OPTIONS registration helper','Routing and OPTIONS',
'Register blueprint GET endpoints with the application’s automatic OPTIONS behavior through add_url_rule.',[
edit(BP,'    def open_resource(','''    def add_readonly_rule(self, rule: str, view_func: t.Callable[..., t.Any]) -> None:
        """Register a GET endpoint that follows the app's OPTIONS policy."""
        self.add_url_rule(rule, view_func=view_func, methods=["GET"])

    def open_resource(''')],
'''from flask import Blueprint, Flask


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
'''),
Change('client-default-environ','Accept default WSGI environment values when creating a test client','Test client',
'Allow reusable request defaults without assigning client.environ_base after creation.',[
edit(CLIENT,'        super().__init__(*args, **kwargs)\n        self.preserve_context', '        defaults = kwargs.pop("environ_defaults", {})\n        super().__init__(*args, **kwargs)\n        self.preserve_context'),
edit(CLIENT,'            "HTTP_USER_AGENT": f"Werkzeug/{_get_werkzeug_version()}",','            "HTTP_USER_AGENT": f"Werkzeug/{_get_werkzeug_version()}",\n            **defaults,')],
'''from flask import Flask, request


def test_client_environ_defaults():
    app = Flask(__name__)
    app.add_url_rule("/", view_func=lambda: request.environ["QUEUE_LABEL"])
    client = app.test_client(environ_defaults={"QUEUE_LABEL": "nightly"})
    assert client.get("/").data == b"nightly"
'''),
Change('blueprint-resource-encoding','Support text encoding on blueprint resources','App and blueprint resources',
'Let a blueprint read a localized text resource through its own root path.',[
edit(BP,RESOURCE,'def open_resource(self, resource: str, mode: str = "rb", *, encoding: str | None = None) -> t.IO[t.AnyStr]:'),
edit(BP,OPEN_RESOURCE,'return open(os.path.join(self.root_path, resource), mode, encoding=encoding)')],
'''from flask import Blueprint


def test_blueprint_text_encoding(tmp_path):
    bp = Blueprint("editor", __name__, root_path=str(tmp_path))
    (tmp_path / "label").write_bytes("été".encode("latin-1"))
    with bp.open_resource("label", "r", encoding="latin-1") as f:
        assert f.read() == "été"
''',"https://github.com/pallets/flask/pull/5504"),
Change('routes-filter-method','Filter the routes command by HTTP method','CLI and dotenv',
'Show only routes accepting the requested HTTP method in the CLI listing.',[
edit(CLI,'@with_appcontext\n'+CHOICE,'@click.option("--method", default=None, help="Only show routes accepting this HTTP method.")\n@with_appcontext\ndef routes_command(sort: str, all_methods: bool, method: str | None) -> None:'),
edit(CLI,ALL_RULES,'rules = [r for r in current_app.url_map.iter_rules() if method is None or method.upper() in (r.methods or set())]')],
'''from flask import Flask
from flask.cli import routes_command


def test_list_post_routes():
    app = Flask(__name__)
    app.add_url_rule("/save", methods=["POST"], endpoint="save", view_func=lambda: "")
    result = app.test_cli_runner().invoke(routes_command, ["--method", "post"])
    assert result.exit_code == 0
    assert "save" in result.output and "static" not in result.output
'''),
Change('read-json-resource','Load JSON config through the application resource API','App and blueprint resources',
'Give the configuration object a cross-file caller of app.open_resource and honor the app’s JSON provider.',[
edit(CONFIG,'    def from_object(','''    def from_json_resource(self, app: t.Any, resource: str) -> bool:
        """Load uppercase options from a JSON document under the application's root."""
        with app.open_resource(resource) as stream:
            return self.from_mapping(app.json.load(stream))

    def from_object(''')],
'''from flask import Flask


def test_config_from_app_resource(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "settings.json").write_text('{"EDITOR_MODE": "review", "ignored": true}')
    assert app.config.from_json_resource(app, "settings.json")
    assert app.config["EDITOR_MODE"] == "review"
    assert "ignored" not in app.config
'''),
Change('instance-resource-encoding','Support encodings when writing instance resources','App and blueprint resources',
'Persist localized instance files in a specified encoding without bypassing instance_path.',[
edit(APP,'def open_instance_resource(self, resource: str, mode: str = "rb") -> t.IO[t.AnyStr]:','def open_instance_resource(self, resource: str, mode: str = "rb", *, encoding: str | None = None) -> t.IO[t.AnyStr]:'),
edit(APP,'return open(os.path.join(self.instance_path, resource), mode)','return open(os.path.join(self.instance_path, resource), mode, encoding=encoding)')],
'''from flask import Flask


def test_instance_resource_roundtrip(tmp_path):
    app = Flask(__name__, instance_path=str(tmp_path))
    with app.open_instance_resource("label", "w", encoding="latin-1") as f:
        f.write("été")
    assert (tmp_path / "label").read_bytes() == "été".encode("latin-1")
''',"https://github.com/pallets/flask/pull/5504"),
Change('client-json-accept','Let test clients request JSON responses explicitly','Test client',
'Offer a GET helper that negotiates a JSON response and retains other request headers.',[
edit(CLIENT,'    def __enter__(self) -> FlaskClient:', '''    def get_json(self, path: str, **kwargs: t.Any) -> TestResponse:
        """GET a resource while requesting a JSON representation."""
        from werkzeug.datastructures import Headers

        headers = Headers(kwargs.pop("headers", None))
        headers.setdefault("Accept", "application/json")
        return self.get(path, headers=headers, **kwargs)

    def __enter__(self) -> FlaskClient:''')],
'''from flask import Flask, request


def test_json_accept_header():
    app = Flask(__name__)
    app.add_url_rule("/", view_func=lambda: {"accept": request.accept_mimetypes.best, "tag": request.headers["X-Tag"]})
    assert app.test_client().get_json("/", headers={"X-Tag": "a"}).json == {"accept": "application/json", "tag": "a"}
'''),
Change('skip-dotenv-whitespace','Tolerate whitespace around FLASK_SKIP_DOTENV values','CLI and dotenv',
'Recognize a quoted false flag with surrounding whitespace in shell configuration.',[
edit(HELPERS,'return val.lower() in ("0", "false", "no")','return val.strip().lower() in ("0", "false", "no")')],
'''from flask.helpers import get_load_dotenv


def test_skip_flag_with_padding(monkeypatch):
    monkeypatch.setenv("FLASK_SKIP_DOTENV", " False ")
    assert get_load_dotenv() is True
'''),
Change('sorted-template-list','Return template names in a stable order','Typing and developer experience',
'Make template enumeration deterministic for tooling and test diagnostics.',[
edit(TEMPLATES,'return list(result)','return sorted(result)')],
'''from flask import Flask


def test_sorted_template_names(tmp_path):
    directory = tmp_path / "templates"
    directory.mkdir()
    for name in ("z.html", "m.html", "a.html"):
        (directory / name).write_text(name)
    app = Flask(__name__, root_path=str(tmp_path))
    assert app.jinja_env.loader.list_templates() == ["a.html", "m.html", "z.html"]
'''),
Change('route-method-validation','Explain which route method is not a string','Routing and OPTIONS',
'Raise a focused registration error for an invalid item in an iterable of methods.',[
edit(ROUTER,'        methods = {item.upper() for item in methods}', '''        normalized_methods = set()
        for item in methods:
            if not isinstance(item, str):
                raise TypeError(f"Route methods must be strings, got {type(item).__name__}.")
            normalized_methods.add(item.upper())
        methods = normalized_methods''')],
'''import pytest
from flask import Flask


def test_invalid_method_item():
    app = Flask(__name__)
    with pytest.raises(TypeError, match="Route methods must be strings, got int"):
        app.add_url_rule("/bad", methods=["GET", 4], view_func=lambda: "")
'''),
Change('cli-factory-build-app','Discover build_app as a named CLI application factory','CLI and dotenv',
'Recognize build_app as a conventional factory after create_app and make_app.',[
edit(CLI,'for attr_name in ("create_app", "make_app"):', 'for attr_name in ("create_app", "make_app", "build_app"):')],
'''from types import ModuleType
from flask import Flask
from flask.cli import find_best_app


def test_build_factory():
    module = ModuleType("example")
    module.build_app = lambda: Flask(__name__)
    assert isinstance(find_best_app(module), Flask)
'''),
Change('typed-cli-result','Expose the Click result type from the Flask CLI test runner','Typing and developer experience',
'Make the test runner return type usable by editor tooling and introspection.',[
edit(CLIENT,'from click.testing import CliRunner','from click.testing import CliRunner\nfrom click.testing import Result'),
edit(CLIENT,'    ) -> t.Any:\n        """Invokes a CLI command', '    ) -> Result:\n        """Invokes a CLI command')],
'''from typing import get_type_hints
from click.testing import Result
from flask.testing import FlaskCliRunner


def test_runner_return_type():
    assert get_type_hints(FlaskCliRunner.invoke)["return"] is Result
''',"https://github.com/pallets/flask/pull/5645"),
Change('client-request-id','Add an example of testing a request-ID header','Test client',
'Document a complete request-header round-trip and exercise it with Flask’s existing test client.',[
edit('docs/testing.rst','.. _testing-cli:', '''Testing request headers
-----------------------

Pass a mapping to the client's ``headers`` argument when exercising middleware
or views that depend on a request identifier::

    response = client.get("/trace", headers={"X-Request-ID": "case-42"})
    assert response.headers["X-Request-ID"] == "case-42"

.. _testing-cli:''')],
'''from flask import Flask, request


def test_request_id_roundtrip():
    app = Flask(__name__)
    @app.get("/trace")
    def trace():
        return "", {"X-Request-ID": request.headers["X-Request-ID"]}
    assert app.test_client().get("/trace", headers={"X-Request-ID": "case-42"}).headers["X-Request-ID"] == "case-42"
'''),
Change('custom-converter-guide','Document testing a custom URL converter','Typing and developer experience',
'Show a developer how to register a converter and assert the converted Python value in a request.',[
edit('docs/index.rst','   testing\n', '   testing\n   queue-example-converter\n'),
('docs/queue-example-converter.rst',None,'''Testing a URL converter
=======================

Flask uses the converters registered on the application URL map. Register your
converter before adding rules. For example, a converter can normalize a slug to
upper case in its ``to_python`` method. A test request to ``/items/blue`` then
passes ``"BLUE"`` into the endpoint. The matching executable example is in
``tests/test_queue_20.py``.
''')],
'''from flask import Flask
from werkzeug.routing import BaseConverter


def test_uppercase_converter():
    class Upper(BaseConverter):
        def to_python(self, value):
            return value.upper()
    app = Flask(__name__)
    app.url_map.converters["upper"] = Upper
    app.add_url_rule("/items/<upper:slug>", view_func=lambda slug: slug)
    assert app.test_client().get("/items/blue").data == b"BLUE"
'''),
]

target_edits = [
edit(CLI,DOTENV,'def load_dotenv(path: str | os.PathLike[str] | None = None, *, encoding: str = "utf-8") -> bool:'),
edit(CLI,'return dotenv.load_dotenv(path, encoding="utf-8")','return dotenv.load_dotenv(path, encoding=encoding)'),
edit(CLI,'        dotenv.load_dotenv(path, encoding="utf-8")','        dotenv.load_dotenv(path, encoding=encoding)'),
edit(APP,RESOURCE,'def open_resource(self, resource: str, mode: str = "rb", *, newline: str | None = None) -> t.IO[t.AnyStr]:'),
edit(APP,OPEN_RESOURCE,'return open(os.path.join(self.root_path, resource), mode, newline=newline)'),
]
target_test = '''from flask import Flask
from flask.cli import load_dotenv


def test_dotenv_file_encoding(tmp_path, monkeypatch):
    from os import environ
    path = tmp_path / "settings"
    path.write_bytes("QUEUE_DEMO_CITY=Montréal\\n".encode("latin-1"))
    monkeypatch.delenv("QUEUE_DEMO_CITY", raising=False)
    assert load_dotenv(path, encoding="latin-1")
    assert environ["QUEUE_DEMO_CITY"] == "Montréal"


def test_resource_raw_newlines(tmp_path):
    app = Flask(__name__, root_path=str(tmp_path))
    (tmp_path / "lines").write_bytes(b"first\\r\\nsecond")
    with app.open_resource("lines", "r", newline="") as stream:
        assert stream.read() == "first\\r\\nsecond"
'''
