# Flask merge queue demonstration

Twenty proposed changes to the same Flask codebase illustrate a working merge queue. Explore the PRs to inspect their diffs, follow their tests, and compare how the queues prepare related changes. This is an independent Merget demonstration using Pallets' open-source framework.

- [Browse the exhibit pull requests](https://github.com/MergetAI/flask-queue-demo/pulls)
- [Inspect the native GitHub merge queue run](https://github.com/MergetAI/flask-queue-demo-github/pulls?q=is%3Apr)
- [Read the exact inputs and commit SHAs](https://github.com/MergetAI/flask-queue-demo/blob/demo-inputs/demo/frozen.json)
- [Read the upstream Flask README](demo/README-flask.md) and [BSD license](LICENSE.txt).

## Inputs

Every change starts at `demo/pr-base`. Two later changes to dotenv encoding and resource newlines are on `demo/target`, the starting point of each queue's `main`. The two files give separate conflicted PRs meaningful requirements to retain. Some sibling PRs interact, and independent changes arrive late in the opening order. Each numbered PR has its own pytest acceptance test. All changes are authored demonstration patches, with a source link where an upstream change inspired the use case.

| Opening order | Pull request | Area |
| --- | --- | --- |
| 1 | Allow an explicit dotenv file to replace existing values | CLI and dotenv |
| 2 | Make automatic OPTIONS configurable across the app | Routing and OPTIONS |
| 3 | Let app resources specify a text encoding | App and blueprint resources |
| 4 | Add a JSON POST shortcut to the test client | Test client |
| 5 | Allow callers to choose default dotenv filenames | CLI and dotenv |
| 6 | Filter the routes command by endpoint prefix | CLI and dotenv |
| 7 | Provide a blueprint-level OPTIONS registration helper | Routing and OPTIONS |
| 8 | Accept default WSGI environment values when creating a test client | Test client |
| 9 | Support text encoding on blueprint resources | App and blueprint resources |
| 10 | Filter the routes command by HTTP method | CLI and dotenv |
| 11 | Load JSON config through the application resource API | App and blueprint resources |
| 12 | Support encodings when writing instance resources | App and blueprint resources |
| 13 | Let test clients request JSON responses explicitly | Test client |
| 14 | Tolerate whitespace around FLASK_SKIP_DOTENV values | CLI and dotenv |
| 15 | Return template names in a stable order | Typing and developer experience |
| 16 | Explain which route method is not a string | Routing and OPTIONS |
| 17 | Discover build_app as a named CLI application factory | CLI and dotenv |
| 18 | Expose the Click result type from the Flask CLI test runner | Typing and developer experience |
| 19 | Add an example of testing a request-ID header | Test client |
| 20 | Document testing a custom URL converter | Typing and developer experience |

The source is Flask 3.0.3, commit [c12a5d87](https://github.com/pallets/flask/commit/c12a5d874c5a014495eb2db8a73f40037bc813ac). Its copyright notices and license are included. These are historical project inputs intended for an isolated test environment.

## Reproduce

To inspect the inputs, clone this repository and check out `demo/pr-base`, `demo/target`, or one of `demo/pr-01` through `demo/pr-20`. On Python 3.12, create a virtual environment and run:

```sh
python -m pip install -r demo/requirements.txt
python -m pip install --no-deps --no-build-isolation -e .
python -m pytest -q
```

To create your own replay, create an empty GitHub repository under your own account or organization. Sign in to GitHub CLI and run `gh auth setup-git` if necessary. From this checkout, run `python demo/seed.py OWNER/EMPTY-REPOSITORY`. It pushes the pinned refs and opens twenty PRs in the recorded order. It leaves native and third-party queue configuration to the operator.

The required test context is **Flask tests**, running on each pull request with a mergeable base, on pushes to the topic branches and queue branches, and on GitHub merge groups. Native GitHub queues require a supporting repository plan and a branch rule targeting `main`. Test on an isolated repository with no deployment workflows. A pull request conflicting with the target can require an author update before it can enter GitHub's native queue.
